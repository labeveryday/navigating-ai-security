"""Single-process exercise harness. No model, payment API, persistent keys or external effects."""
import hashlib
import hmac
import json
import secrets
from dataclasses import asdict, dataclass, fields
from threading import Lock


@dataclass(frozen=True)
class Payment:
    tenant: str
    claim: str
    revision: int
    credits: int
    action: str = "pay"


@dataclass(frozen=True)
class Binding:
    """A snapshot taken from trusted services at review and read again at dispatch."""
    principal: str
    worker: str
    task: str
    audience: str
    payment: Payment
    policy_version: int
    tool_digest: str


@dataclass(frozen=True)
class Live:
    binding: Binding
    now: int
    user_permissions: frozenset
    worker_permissions: frozenset
    consent: frozenset
    policy_online: bool = True


@dataclass(frozen=True)
class Passage:
    """From the index's access metadata. The model never fills in these fields."""
    tenant: str
    version: int
    published: bool


@dataclass(frozen=True)
class Approval:
    binding: Binding
    issued: int
    expires: int
    nonce: str


@dataclass(frozen=True)
class Ticket:
    approval: Approval
    tag: bytes


def canonical(record):
    # Both ends use this one closed Python schema with integer amounts.
    return json.dumps(asdict(record), sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("repeated key")
    return dict(pairs)


def parse_payment(raw):
    if type(raw) is not bytes or len(raw) > 1024:
        raise ValueError("invalid size")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
    if type(data) is not dict or set(data) != {f.name for f in fields(Payment)}:
        raise ValueError("unexpected fields")
    for key in ("tenant", "claim", "action"):
        if type(data[key]) is not str or not data[key].isascii() or not data[key].isalnum():
            raise ValueError("invalid identifier")
    for key in ("revision", "credits"):
        if type(data[key]) is not int or data[key] < 1:
            raise ValueError("expected positive integer")
    return Payment(**data)


def decision(value):
    """Fail closed on a policy bug without confusing it with a deliberate denial."""
    if type(value) is not bool:
        raise TypeError("decision must be bool")
    return value


class Issuer:
    """Trusted test fixture. Only the fixture issues new approvals."""

    def __init__(self):
        self._key = secrets.token_bytes(32)

    def issue(self, binding, issued=10, expires=20):
        approval = Approval(binding, issued, expires, secrets.token_hex(16))
        return Ticket(approval, hmac.digest(self._key, canonical(approval), hashlib.sha256))

    def ledger(self):
        """Start a separate simulation under the same ephemeral MAC key."""
        return Ledger(self._key)


class Ledger:
    """One simulation. The nonce and claim records live only in this process."""

    def __init__(self, key):
        self._key = key
        self._lock = Lock()
        self._used = set()
        self._paid = set()

    def dispatch(self, policy, live, ticket, raw):
        """One decision against an immutable snapshot, under a single lock."""
        if type(ticket) is not Ticket or type(ticket.tag) is not bytes:
            return False
        approval = ticket.approval
        if (type(approval) is not Approval or type(approval.binding) is not Binding
                or type(approval.binding.payment) is not Payment):
            return False
        try:
            proposal = parse_payment(raw)
            expected = hmac.digest(self._key, canonical(approval), hashlib.sha256)
        except (TypeError, ValueError, RecursionError):
            return False
        if not hmac.compare_digest(ticket.tag, expected):
            return False
        with self._lock:
            if not decision(policy.authorize(live, approval, proposal)):
                return False
            # Denied attempts must never spend a grant. A reissued grant must
            # never pay a claim twice, even after a revision or a new session.
            key = (proposal.tenant, proposal.claim)
            if approval.nonce in self._used or key in self._paid:
                return False
            self._used.add(approval.nonce)
            self._paid.add(key)
            return True

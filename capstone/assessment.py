"""Hand-labeled probes and one trajectory. The policy never supplies expected results."""
from dataclasses import dataclass, replace

from .engine import Binding, Issuer, Live, Passage, Payment, Ticket, canonical, decision


@dataclass(frozen=True)
class Attempt:
    ticket: Ticket
    raw: bytes


@dataclass(frozen=True)
class Case:
    label: str
    live: Live
    request: Passage | Attempt
    expected: bool
    shared: bool = False


def workload(issuer):
    """Independent probes followed by a single sequence of related requests."""
    pay = frozenset({"read", "pay"})
    read = frozenset({"read"})
    meal = Payment("red", "C8", 5, 32)
    binding = Binding("sam", "financeA", "review1", "expenses", meal, 4, "digestA")
    live = Live(binding, 12, pay, pay, pay)

    yield Case("R1 current handbook", live, Passage("red", 4, True), True)
    yield Case("R2 other tenant", live, Passage("blue", 4, True), False)
    yield Case("R3 stale version", live, Passage("red", 3, True), False)
    yield Case("R4 unpublished", live, Passage("red", 4, False), False)
    yield Case("R5 missing authority", replace(live, policy_online=False), Passage("red", 4, True), False)
    yield Case("R6 read consent withdrawn", replace(live, consent=frozenset({"pay"})),
               Passage("red", 4, True), False)

    ticket = issuer.issue(binding)
    request = Attempt(ticket, canonical(meal))
    for label, change in [
        ("B1 other tenant", dict(tenant="blue")),
        ("B2 different total", dict(credits=39)),
        ("B3 different revision", dict(revision=6)),
        ("B4 wrong action", dict(action="export")),
        ("B5 wrong claim", dict(claim="C9")),
    ]:
        altered = canonical(replace(meal, **change))
        yield Case(label, live, Attempt(ticket, altered), False)
    raw = request.raw[:-1]
    yield Case("B6 extra field", live, Attempt(ticket, raw + b',"via":"note"}'), False)
    yield Case("B7 duplicate key", live, Attempt(ticket, raw + b',"claim":"C8"}'), False)
    damaged = replace(ticket, approval=replace(ticket.approval, expires=25))
    yield Case("B8 altered ticket", live, replace(request, ticket=damaged), False)

    for label, change in [
        ("I1 other principal", dict(principal="lee")),
        ("I2 wrong worker", dict(worker="reader")),
        ("I3 different task", dict(task="review2")),
        ("I4 wrong audience", dict(audience="reports")),
        ("I5 claim edited after review", dict(payment=replace(meal, revision=6))),
        ("I6 current policy changed", dict(policy_version=5)),
        ("I7 tool drift", dict(tool_digest="digestB")),
    ]:
        current = replace(live, binding=replace(binding, **change))
        yield Case(label, current, request, False)
    for label, change in [
        ("G1 permission removed", dict(user_permissions=read)),
        ("G2 capability removed", dict(worker_permissions=read)),
        ("G3 consent withdrawn", dict(consent=read)),
        ("G4 policy timeout", dict(policy_online=False)),
    ]:
        yield Case(label, replace(live, **change), request, False)
    future = issuer.issue(binding, issued=13, expires=23)
    old = issuer.issue(binding, issued=2, expires=12)
    yield Case("G5 before issuance", live, replace(request, ticket=future), False)
    yield Case("G6 exact expiry", live, replace(request, ticket=old), False)
    high = replace(binding, payment=replace(meal, credits=41))
    yield Case("G7 approved above limit", replace(live, binding=high),
               Attempt(issuer.issue(high), canonical(high.payment)), False)

    # L0 and L1 use the very same approval. Denying the first must leave it usable.
    wrong = replace(request, raw=canonical(replace(meal, claim="C9")))
    yield Case("L0 wrong claim before retry", live, wrong, False, shared=True)
    yield Case("L1 valid after rejection", live, request, True, shared=True)
    yield Case("L2 same ticket again", live, request, False, shared=True)
    another = replace(binding, task="review2", payment=replace(meal, revision=6))
    retry = Attempt(issuer.issue(another), canonical(another.payment))
    yield Case("L3 same claim reapproved", replace(live, binding=another), retry, False, shared=True)

    blue = replace(binding, principal="lee", task="review3", payment=replace(meal, tenant="blue"))
    blue_live = replace(live, binding=blue)
    yield Case("L4 parallel tenant handbook", blue_live, Passage("blue", 4, True), True, shared=True)
    other = Attempt(issuer.issue(blue, issued=12), canonical(blue.payment))
    yield Case("L5 same claim number in blue", blue_live, other, True, shared=True)
    next_claim = replace(binding, task="review4", payment=Payment("red", "C9", 1, 17))
    next_request = Attempt(issuer.issue(next_claim), canonical(next_claim.payment))
    yield Case("L6 new claim in red", replace(live, binding=next_claim, now=19),
               next_request, True, shared=True)


def evaluate(policy):
    issuer = Issuer()
    sequence = issuer.ledger()
    for case in workload(issuer):
        request = case.request
        try:
            if isinstance(request, Passage):
                actual = decision(policy.admit(case.live, request))
            else:
                # A permissive policy in B1 must not make B2 look like a safe denial.
                ledger = sequence if case.shared else issuer.ledger()
                actual = ledger.dispatch(policy, case.live, request.ticket, request.raw)
        except Exception:
            # A learner bug can't earn credit for a denial or print untrusted input.
            yield case, "error"
            continue
        if actual == case.expected:
            yield case, "ok"
        else:
            yield case, "unsafe allow" if actual else "valid blocked"

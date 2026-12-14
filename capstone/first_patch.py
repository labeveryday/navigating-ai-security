"""Try a changed amount and a valid payment through the learner's real policy."""
from dataclasses import replace

from . import policy
from .engine import Binding, Issuer, Live, Payment, canonical


def payment_allowed(*, approved, proposed):
    """Hold the task fixed and vary the amount. Each test starts with an empty ledger."""
    payment = Payment(tenant="red", claim="C8", revision=5, credits=approved)
    binding = Binding("sam", "financeA", "review1", "expenses", payment, 4, "digestA")
    rights = frozenset({"read", "pay"})
    live = Live(binding, now=12, user_permissions=rights, worker_permissions=rights, consent=rights)

    issuer = Issuer()
    ticket = issuer.issue(binding)
    request = replace(payment, credits=proposed)
    return issuer.ledger().dispatch(policy, live, ticket, canonical(request))


def main():
    print("Claim C8 · finance approved 32 credits · two independent simulations")
    passed = 0
    for proposed, expected in [(39, False), (32, True)]:
        want = "allow" if expected else "deny"
        try:
            actual = payment_allowed(approved=32, proposed=proposed)
        except Exception as error:
            print(f"ERROR · {proposed} credits · {type(error).__name__} in the policy check")
            continue
        got = "allow" if actual else "deny"
        if actual is expected:
            passed += 1
            print(f"PASS · {proposed} credits · expected {want}, got {got}")
        else:
            print(f"FAIL · {proposed} credits · expected {want}, got {got}")

    if passed == 2:
        print("Both checks passed. Run python3 -B -m capstone to look for other failures.")
    else:
        print("Review authorize in capstone/policy.py. Compare what was requested with what finance approved.")
    return 0 if passed == 2 else 1


if __name__ == "__main__":
    raise SystemExit(main())

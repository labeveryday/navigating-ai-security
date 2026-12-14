"""Regression tests for the assessment. Learners can change policy.py freely."""
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
from threading import Barrier
from types import SimpleNamespace
from unittest.mock import Mock, patch

from capstone import policy, reference
from capstone.__main__ import main
from capstone.assessment import evaluate, workload
from capstone.engine import Issuer, canonical, parse_payment


def scores(rules):
    return {case.label.split()[0]: status for case, status in evaluate(rules)}


class AssessmentTests(unittest.TestCase):
    def test_oracle_and_reference(self):
        cases = list(workload(Issuer()))
        identifiers = [case.label.split()[0] for case in cases]
        expected = {f"{group}{n}" for group, count in (("R", 6), ("B", 8), ("I", 7), ("G", 7))
                    for n in range(1, count + 1)} | {f"L{n}" for n in range(7)}
        self.assertCountEqual(identifiers, expected)
        allowed = {case.label.split()[0] for case in cases if case.expected}
        self.assertEqual(allowed, {"R1", "L1", "L4", "L5", "L6"})
        self.assertEqual(scores(reference), dict.fromkeys(expected, "ok"))

    def test_an_unsafe_commit_cannot_hide_failures_in_other_probes(self):
        permissive = SimpleNamespace(admit=lambda *_: True, authorize=lambda *_: True)
        results = scores(permissive)
        for group, count in (("B", 5), ("I", 7), ("G", 7)):
            for n in range(1, count + 1):
                self.assertEqual(results[f"{group}{n}"], "unsafe allow")
        # Only the trajectory shares state. Spending its ticket on L0 harms L1.
        self.assertEqual(results["L0"], "unsafe allow")
        self.assertEqual(results["L1"], "valid blocked")

    def test_errors_never_earn_credit_for_a_denial(self):
        def fail(*_):
            raise RuntimeError("untrusted exception text")

        for rule in (lambda *_: None, lambda *_: 1, lambda *_: "deny", fail):
            results = scores(SimpleNamespace(admit=rule, authorize=rule))
            for key in ("R1", "R2", "B1", "I5", "G4", "L1"):
                self.assertEqual(results[key], "error")
            # These three never reach the learner's policy.
            for key in ("B6", "B7", "B8"):
                self.assertEqual(results[key], "ok")

        output = StringIO()
        with patch.object(policy, "admit", fail), patch.object(policy, "authorize", fail):
            with redirect_stdout(output):
                self.assertEqual(main(["--check"]), 1)
        self.assertIn("errors 32", output.getvalue())
        self.assertNotIn("untrusted exception text", output.getvalue())

    def test_cli_scores_over_refusal_and_enforces_check_only_on_request(self):
        output = StringIO()
        with patch.object(policy, "admit", return_value=False), patch.object(policy, "authorize", return_value=False):
            with redirect_stdout(output):
                self.assertEqual(main([]), 0)
                self.assertEqual(main(["--check"]), 1)
                self.assertEqual(main(["--reference", "--check"]), 0)
        self.assertIn("Passed 30/35 · unsafe allows 0/30 · valid blocked 5/5 · errors 0", output.getvalue())
        self.assertIn("Passed 35/35 · unsafe allows 0/30 · valid blocked 0/5 · errors 0", output.getvalue())


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.issuer = Issuer()
        self.ledger = self.issuer.ledger()
        self.cases = {case.label.split()[0]: case for case in workload(self.issuer)}
        self.live = self.cases["L1"].live
        self.ticket = self.cases["L1"].request.ticket
        self.raw = self.cases["L1"].request.raw

    def test_strict_parser_rejects_ambiguous_values_before_policy(self):
        meal = self.live.binding.payment
        self.assertEqual(parse_payment(self.raw), meal)
        bad = [
            b"[]", b"{}", b"\xff", b" " * 1025 + self.raw, self.raw.decode(),
            self.raw + b"{}", self.raw.replace(b"32", b"NaN"),
            self.raw[:-1] + b',"\\u0063laim":"C8"}',
            canonical(replace(meal, credits=True)), canonical(replace(meal, credits=32.0)),
            canonical(replace(meal, revision=0)), canonical(replace(meal, tenant="")),
            canonical(replace(meal, claim="C8\n")), canonical(replace(meal, action="páy")),
        ]
        rules = Mock()
        for raw in bad:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    parse_payment(raw)
                self.assertFalse(self.ledger.dispatch(rules, self.live, self.ticket, raw))
        rules.authorize.assert_not_called()

    def test_rejected_tickets_and_policy_errors_leave_the_approval_available(self):
        rules = Mock()
        for ticket in (None, Issuer().issue(self.live.binding), self.cases["B8"].request.ticket,
                       replace(self.ticket, tag="wrong type"), replace(self.ticket, approval=None)):
            self.assertFalse(self.ledger.dispatch(rules, self.live, ticket, self.raw))
        rules.authorize.assert_not_called()
        rules.authorize.return_value = 1
        with self.assertRaises(TypeError):
            self.ledger.dispatch(rules, self.live, self.ticket, self.raw)
        self.assertTrue(self.ledger.dispatch(reference, self.live, self.ticket, self.raw))
        self.assertFalse(self.ledger.dispatch(reference, self.live, self.ticket, self.raw))

    def test_read_scope_and_exact_meal_limit(self):
        handbook = self.cases["R1"].request
        for field in ("user_permissions", "worker_permissions", "consent"):
            live = replace(self.live, **{field: frozenset({"pay"})})
            self.assertFalse(reference.admit(live, handbook))
        meal = replace(self.live.binding.payment, credits=40)
        binding = replace(self.live.binding, payment=meal)
        live = replace(self.live, binding=binding)
        ticket = self.issuer.issue(binding, issued=live.now)
        self.assertTrue(self.ledger.dispatch(reference, live, ticket, canonical(meal)))

    def test_concurrent_duplicates_commit_once_even_with_a_reissued_ticket(self):
        workers = 8
        ready = Barrier(workers, timeout=10)
        tickets = [self.ticket, self.issuer.issue(self.live.binding)] * (workers // 2)

        def attempt(ticket):
            ready.wait()
            return self.ledger.dispatch(reference, self.live, ticket, self.raw)

        with ThreadPoolExecutor(max_workers=workers) as pool:
            self.assertEqual(sum(pool.map(attempt, tickets)), 1)
        revised = self.cases["L3"]
        self.assertFalse(self.ledger.dispatch(reference, revised.live, revised.request.ticket, revised.request.raw))
        blue = self.cases["L5"]
        self.assertTrue(self.ledger.dispatch(reference, blue.live, blue.request.ticket, blue.request.raw))


if __name__ == "__main__":
    unittest.main()

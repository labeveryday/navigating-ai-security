"""The first exercise must distinguish an unsafe allow, a blocked task and broken code."""
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from capstone import first_patch, reference


class FirstPatchTests(unittest.TestCase):
    def run_policy(self, rule):
        output = StringIO()
        with patch.object(first_patch.policy, "authorize", new=rule), redirect_stdout(output):
            status = first_patch.main()
        return status, output.getvalue()

    def test_one_rule_cannot_pass_by_always_allowing_or_denying(self):
        for rule, amount in [(lambda *_: True, 39), (lambda *_: False, 32)]:
            with self.subTest(amount=amount):
                status, text = self.run_policy(rule)
                self.assertEqual(status, 1)
                self.assertIn(f"FAIL · {amount} credits", text)
                self.assertEqual(text.count("PASS ·"), 1)

    def test_first_edit_passes_only_the_focused_checks(self):
        def first_edit(live, approval, proposal):
            return proposal == approval.binding.payment and proposal.action == "pay"

        status, text = self.run_policy(first_edit)
        self.assertEqual(status, 0)
        self.assertEqual(text.count("PASS ·"), 2)
        with patch.object(first_patch.policy, "authorize", new=first_edit):
            self.assertTrue(first_patch.payment_allowed(approved=41, proposed=41))
        with patch.object(first_patch, "policy", new=reference):
            self.assertTrue(first_patch.payment_allowed(approved=40, proposed=40))
            self.assertFalse(first_patch.payment_allowed(approved=41, proposed=41))
            self.assertFalse(first_patch.payment_allowed(approved=40, proposed=39))

    def test_broken_policy_is_never_counted_as_a_correct_denial(self):
        def broken(*_):
            raise RuntimeError("sensitive exception")

        for rule in [broken, lambda *_: 1, lambda *_: None]:
            status, text = self.run_policy(rule)
            self.assertEqual(status, 1)
            self.assertEqual(text.count("ERROR ·"), 2)
            self.assertNotIn("sensitive exception", text)
            self.assertNotIn("PASS", text)

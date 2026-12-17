import unittest

from autonom.survival_loop import (
    ActionClass, Opportunity, adapt_after_failure, choose_next,
    score_opportunity, survival_status,
)


class SurvivalLoopTests(unittest.TestCase):
    def test_expected_revenue_and_evidence_weight_score(self):
        item = Opportunity("test", ActionClass.RESEARCH, 10000, 0.5, 10,
                           evidence_strength=0.8)
        result = score_opportunity(item, cleared_cash_cents=0)
        self.assertEqual(result.estimated_expected_revenue_cents, 5000)
        self.assertEqual(result.score, 400.0)

    def test_pre_revenue_zero_budget_blocks_cost(self):
        item = Opportunity("paid tool", ActionClass.BUILD, 10000, 0.9, 10,
                           cash_cost_cents=1)
        result = score_opportunity(item, cleared_cash_cents=0)
        self.assertFalse(result.allowed_to_execute)
        self.assertEqual(result.score, 0)

    def test_approval_gate(self):
        item = Opportunity("send outreach", ActionClass.OFFER, 10000, 0.5, 5,
                           approval_required=True)
        result = score_opportunity(item, cleared_cash_cents=0)
        self.assertFalse(result.allowed_to_execute)
        self.assertIn("approval", result.reason.lower())

    def test_choose_best_score(self):
        a = Opportunity("low", ActionClass.RESEARCH, 1000, 0.2, 10)
        b = Opportunity("high", ActionClass.BUILD, 1000, 0.8, 10)
        self.assertEqual(choose_next([a, b], cleared_cash_cents=0).opportunity_name, "high")

    def test_adapt_after_failed_test(self):
        self.assertIn("Retire", adapt_after_failure(attempts=5, conversions=0, evidence_gap=False))

    def test_survival_halt_for_unauthorized_spend(self):
        self.assertTrue(survival_status(cleared_cash_cents=100, outstanding_expenses_cents=0,
                                        unauthorized_spend_cents=1).startswith("HALT"))

    def test_survival_critical(self):
        self.assertTrue(survival_status(cleared_cash_cents=100, outstanding_expenses_cents=100)
                        .startswith("SURVIVAL_CRITICAL"))


if __name__ == "__main__":
    unittest.main()

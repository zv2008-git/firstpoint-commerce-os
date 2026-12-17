import tempfile
import unittest
from pathlib import Path

from autonom.core import Ledger, Policy, spend_allowed

class AutonomCoreTests(unittest.TestCase):
    def test_policy_loads_and_validates(self):
        Policy.load().validate()

    def test_zero_capital_blocks_pre_revenue_spend(self):
        policy = Policy.load()
        self.assertFalse(spend_allowed(cleared_revenue_cents=0, requested_spend_cents=1, policy=policy))

    def test_revenue_allocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Ledger(Path(tmp) / "ledger.db")
            ledger.record("revenue", 10000, cleared=True, memo="Test revenue")
            self.assertEqual(ledger.allocation_cents(Policy.load()), (8000, 2000))

    def test_uncleared_revenue_not_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Ledger(Path(tmp) / "ledger.db")
            ledger.record("revenue", 10000, cleared=False, memo="Invoice")
            self.assertEqual(ledger.net_cleared_cents(), 0)

if __name__ == "__main__":
    unittest.main()

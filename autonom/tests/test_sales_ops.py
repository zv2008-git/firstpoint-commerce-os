import unittest
from autonom.sales_ops import Prospect, score_prospect, contact_allowed

class SalesOpsTests(unittest.TestCase):
    def test_score(self):
        self.assertEqual(score_prospect(True, True, True, True, True), 100)
        self.assertEqual(score_prospect(False, False, False, False), 0)

    def test_prospect_validation(self):
        Prospect("Local HVAC", "Austin, TX", stage="researched", fit_score=70).validate()
        with self.assertRaises(ValueError):
            Prospect("", "Austin, TX").validate()
        with self.assertRaises(ValueError):
            Prospect("Local HVAC", "Austin, TX", stage="sent", fit_score=70).validate()

    def test_contact_approval_gate(self):
        self.assertFalse(contact_allowed("researched", True))
        self.assertFalse(contact_allowed("approved_to_contact", False))
        self.assertTrue(contact_allowed("approved_to_contact", True))

if __name__ == "__main__":
    unittest.main()

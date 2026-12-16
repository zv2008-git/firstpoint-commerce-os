import unittest

from scripts.underwrite import UnderwritingInputs, calculate_mao


class UnderwritingTests(unittest.TestCase):
    def test_calculates_conservative_mao(self):
        values = UnderwritingInputs(
            arv=300000,
            repairs=25000,
            buyer_costs=10000,
            buyer_min_profit=40000,
            assignment_fee=10000,
            seller_closing_costs=5000,
        )
        self.assertEqual(calculate_mao(values), 210000)

    def test_rejects_zero_arv(self):
        values = UnderwritingInputs(0, 1, 1, 1, 1, 1)
        with self.assertRaises(ValueError):
            calculate_mao(values)

    def test_rejects_negative_inputs(self):
        values = UnderwritingInputs(300000, -1, 1, 1, 1, 1)
        with self.assertRaises(ValueError):
            calculate_mao(values)


if __name__ == "__main__":
    unittest.main()

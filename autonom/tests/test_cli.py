import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from autonom.cli import dollars_to_cents, main


class AutonomCliTests(unittest.TestCase):
    def test_dollar_parser(self):
        self.assertEqual(dollars_to_cents("12.34"), 1234)

    def test_dollar_parser_rejects_precision_over_two_places(self):
        with self.assertRaises(Exception):
            dollars_to_cents("1.001")

    def test_report_and_pre_revenue_spend_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = str(Path(tmp) / "ledger.sqlite3")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--db", db, "report"]), 0)
            self.assertIn("Net cleared ledger cash: $0.00", out.getvalue())

            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--db", db, "spend-check", "1.00"]), 2)

    def test_recorded_cleared_revenue_generates_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = str(Path(tmp) / "ledger.sqlite3")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--db", db, "record", "revenue", "10.00", "--cleared", "--memo", "test sale"]), 0)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--db", db, "report"]), 0)
            self.assertIn("Net cleared ledger cash: $10.00", out.getvalue())
            self.assertIn("Reinvestment allocation (80%): $8.00", out.getvalue())


if __name__ == "__main__":
    unittest.main()

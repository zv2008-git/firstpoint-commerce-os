import tempfile
import unittest
from pathlib import Path

from autonom.runtime import Runtime, RuntimeStore
from autonom.survival_loop import ActionClass, Opportunity


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = RuntimeStore(Path(self.temp.name) / "runtime.sqlite3")
        self.runtime = Runtime(self.store)

    def tearDown(self):
        self.temp.cleanup()

    def opportunity(self, *, approval=False):
        return Opportunity("market research", ActionClass.RESEARCH, 10000, 0.4, 60,
                          cash_cost_cents=0, evidence_strength=0.8,
                          approval_required=approval)

    def test_cycle_queues_only_plan_and_external_execution_disabled(self):
        result = self.runtime.cycle(lambda: [self.opportunity()], cleared_cash_cents=0)
        self.assertEqual(result["status"], "planned")
        self.assertEqual(result["external_execution"], "disabled")
        self.assertEqual(self.store.pending_tasks()[0]["status"], "queued")

    def test_approval_needed_task_waits(self):
        result = self.runtime.cycle(lambda: [self.opportunity(approval=True)], cleared_cash_cents=0)
        self.assertTrue(result["approval_required"])
        self.assertEqual(self.store.pending_tasks()[0]["status"], "pending_approval")

    def test_empty_planner_idle(self):
        result = self.runtime.cycle(lambda: [], cleared_cash_cents=0)
        self.assertEqual(result["status"], "idle")
        self.assertEqual(self.store.pending_tasks(), [])

    def test_planner_error_logged_and_bounded(self):
        def broken():
            raise RuntimeError("provider unavailable")
        result = self.runtime.cycle(broken, cleared_cash_cents=0)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error_type"], "RuntimeError")

    def test_invalid_event_type_rejected(self):
        with self.assertRaises(ValueError):
            self.store.append_event(" ", {})


if __name__ == "__main__":
    unittest.main()

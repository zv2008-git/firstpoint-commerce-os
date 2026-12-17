import os
import unittest
from unittest.mock import patch

from autonom.planner import build_opportunities


class PlannerTests(unittest.TestCase):
    def test_missing_key_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "OPENAI_API_KEY"):
                build_opportunities()


if __name__ == "__main__":
    unittest.main()

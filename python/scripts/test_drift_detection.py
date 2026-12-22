
import unittest

from python.scripts.drift_detection_engine import (
    classify_plan_exit_code
)


class TestDriftDetection(unittest.TestCase):

    def test_no_drift(self):
        self.assertEqual(
            classify_plan_exit_code(0),
            "NO_DRIFT"
        )

    def test_drift_detected(self):
        self.assertEqual(
            classify_plan_exit_code(2),
            "DRIFT_DETECTED"
        )

    def test_terraform_error(self):
        self.assertEqual(
            classify_plan_exit_code(1),
            "ERROR"
        )

    def test_invalid_exit_code(self):
        self.assertEqual(
            classify_plan_exit_code(99),
            "ERROR"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

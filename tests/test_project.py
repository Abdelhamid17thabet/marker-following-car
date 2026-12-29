"""Run with: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src/raspberry_pi"), str(ROOT / "src/analysis")]
from analyse_log import analyse  # noqa: E402
from control import motor_speeds, pixel_error  # noqa: E402


class Control(unittest.TestCase):
    def test_error_is_zero_in_the_middle_and_limited_at_the_edges(self):
        self.assertEqual(pixel_error(320, 640), 0)
        self.assertEqual(pixel_error(330.9, 640), 10)
        self.assertEqual(pixel_error(0, 640), -255)
        self.assertEqual(pixel_error(639, 640), 255)

    def test_speeds(self):
        self.assertEqual(motor_speeds(0), (50, 50))
        self.assertEqual(motor_speeds(20), (40, 60))
        self.assertEqual(motor_speeds(-255), (100, 30))
        self.assertEqual(motor_speeds(255), (30, 100))


class RecordedLog(unittest.TestCase):
    def test_figures_quoted_in_the_readme(self):
        result = analyse(ROOT / "data/system_logs.csv")
        self.assertEqual(result["rows"], 447)
        self.assertEqual(result["frame numbers missing from the log"], 14)
        self.assertEqual(result["mean time per frame (ms)"], 33.4)
        self.assertEqual(result["frames per second"], 29.9)
        self.assertEqual(result["rows where the motor speeds do not match the control law"], 0)
        self.assertEqual(result["recovery times (s)"], [2.42, 4.45, 4.18, 1.22])


if __name__ == "__main__":
    unittest.main()

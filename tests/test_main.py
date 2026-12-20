import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
from main import risk_level, risk_score


class RiskScoreTests(unittest.TestCase):
    def test_small_change_experienced_author_all_tests_pass_is_low(self):
        score = risk_score(2, 40, 6, 50, 50)
        self.assertEqual(risk_level(score), "low")

    def test_huge_change_no_tests_is_high(self):
        score = risk_score(80, 5000, 0, 0, 50)
        self.assertEqual(risk_level(score), "high")

    def test_score_is_bounded(self):
        self.assertLessEqual(risk_score(10**6, 10**6, 0, 0, 1), 100)
        self.assertGreaterEqual(risk_score(0, 0, 50, 10, 10), 0)

    def test_failing_tests_raise_score(self):
        passing = risk_score(10, 300, 3, 50, 50)
        failing = risk_score(10, 300, 3, 25, 50)
        self.assertGreater(failing, passing)


if __name__ == "__main__":
    unittest.main()

import unittest
from read_time import estimate


class DurationTests(unittest.TestCase):
    def test_long_story_and_holds(self):
        result = estimate("दो शब्द", 1, "एक " * 350, 12)
        self.assertEqual(result["estimated_total_seconds"], 187)

    def test_invalid_inputs(self):
        for args in [("", 1, "a", 1), ("a", 0, "b", 1),
                     ("a", 2, "b", -1), ("a", 2, "b", float("nan"))]:
            with self.assertRaises(ValueError):
                estimate(*args)

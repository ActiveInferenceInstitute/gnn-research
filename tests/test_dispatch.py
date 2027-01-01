import unittest
from copy import deepcopy

from dispatch import PLAN, verify


class TestPlan(unittest.TestCase):
    def test_complete(self):
        verify(PLAN)

    def test_missing(self):
        with self.assertRaises(ValueError):
            verify(PLAN[:-1])

    def test_collision(self):
        plan = deepcopy(PLAN)
        plan[-1]["branch"] = plan[0]["branch"]
        with self.assertRaises(ValueError):
            verify(plan)

import unittest
from dataclasses import replace

from scripts import generative as m


class DependencyAudit(unittest.TestCase):
    def test_parentless_outputs_lack_independent_derivations(self):
        bare = {k: m.issue(k, k, (), 1) for k in ("result", "expectation")}
        self.assertTrue(m.decide(bare)["pinned"])
        self.assertFalse(m.decide(bare)["ancestry"])

    def test_custody(self):
        for mode in ["missing", "tamper", "pin", "shared", "circular"]:
            self.assertFalse(m.decide(m.construct(mode, 1, 1))["ancestry"])

    def test_common_protocol(self):
        graph = m.construct("clean", 1, 1)
        self.assertTrue(m.decide(graph)["ancestry"])
        self.assertEqual(m.lineage(graph, "expectation") & m.lineage(graph, "result"), {"design"})

    def test_undetectable(self):
        self.assertEqual(m.construct("clean", 0, 0), m.construct("concealed", 0, 1))

    def test_wrong_value(self):
        self.assertFalse(m.decide(m.construct("clean", 1, 0))["agreement"])

    def test_cycle(self):
        graph = m.construct("clean", 1, 1)
        graph["design"] = replace(graph["design"], inputs=(("result", "x"),))
        with self.assertRaisesRegex(ValueError, "cyclic"):
            m.lineage(graph, "result")

    def test_different_root(self):
        graph = m.construct("clean", 1, 1)
        graph["calculation"] = replace(graph["calculation"], tree="x")
        self.assertFalse(m.decide(graph)["ancestry"])

    def test_leakage(self):
        item = m.world(2, "concealed")
        self.assertNotIn("mode", item["public"])
        self.assertIn("mode", item["truth"])

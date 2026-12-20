import unittest
from compiler import synthesize
from experiment import TRACES, experiment


class SynthesisTests(unittest.TestCase):
    def setUp(self):
        self.one = synthesize(TRACES[:1], "v1")
        self.two = synthesize(TRACES, "v1")

    def test_fit_is_not_identification(self):
        self.assertEqual(len(self.one.programs), 8)
        self.assertEqual(len(self.two.programs), 1)

    def test_safe_agreement(self):
        self.assertEqual(self.one.suggest("ash/ash","v1"), ("ash", "local"))

    def test_disagreement(self):
        self.assertIsNone(self.one.suggest("ash/elm","v1")[0])

    def test_generalization(self):
        self.assertEqual(self.two.suggest(" ASH /north","v1")[0],"ash")

    def test_drift(self):
        self.assertIsNone(self.two.suggest("ash/ash","v2")[0])

    def test_bad_shape(self):
        for invalid in ["ash", "ash/", "/ash", " /a", "x/y/z"]:
            self.assertIsNone(self.two.suggest(invalid,"v1")[0])

    def test_contradictory_examples(self):
        with self.assertRaises(ValueError):
            synthesize(TRACES + [("iris/iris", "xyz")], "v1")

    def test_reproducible(self):
        self.assertEqual(self.two, synthesize(reversed(TRACES),"v1"))
        data = experiment()
        self.assertEqual(len(data["cases"]), 48)
        self.assertGreater(data["summary"]["guarded"]["local"], 0)
        self.assertEqual(data["summary"]["guarded"]["wrong_local"], 0)

    def test_undeclared_change_is_invisible(self):
        self.assertNotEqual(self.two.suggest("ash/elm","v1")[0], "elm")

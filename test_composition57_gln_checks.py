from unittest import TestCase

from composition.lvii_pilot.gln.checks import (
    accepted,
    accepted_plain,
    inventory,
    rejected,
)

SUMMARY = """con-leche: check done: 4 declarations t=1s
con-leche: check done: 3 declarations t=2s
con-leche: accepted 3 declarations, 2 axioms justified by the solution /lab/one.ndjson (4 declarations accepted) (--verified)
con-leche: theorem t justified by the solution
con-leche: theorem u justified by the solution
"""


class KernelEvidenceTests(TestCase):
    def test_comparison(self):
        self.assertEqual(accepted(SUMMARY), (3, 4, {"t", "u"}))
        for bad in (
            SUMMARY.replace("theorem u", "theorem t"),
            SUMMARY.replace("2 axioms", "1 axioms"),
            SUMMARY.replace("--verified", "fast"),
            SUMMARY.replace("done: 4", "done: 3"),
            SUMMARY + SUMMARY,
        ):
            with self.assertRaises(AssertionError):
                accepted(bad)

    def test_holes_are_direct(self):
        rows = [
            "1\taxiom\tpropext\t\t",
            "2\taxiom\tClassical.choice\t\t",
            "3\taxiom\tQuot.sound\t\t",
            "4\taxiom\tsorryAx\t\t",
            "5\tthm\tt\t1\t3,4",
            "6\tthm\tu\t4,5\t",
            "7\tthm\tv\t1\t5,6",
            "8\tthm\tw\t14\t34",
        ]
        data, holes, names = inventory(rows, True)
        self.assertEqual(holes, {"t", "u"})
        self.assertEqual(data["direct_admissions"], 2)
        self.assertEqual(len(names), 8)
        with self.assertRaises(AssertionError):
            inventory(rows)
        with self.assertRaises(AssertionError):
            inventory(rows + ["9\taxiom\textra\t\t"], True)

    def test_no_false_verdict(self):
        plain = "con-leche: accepted 42 declarations (--verified)"
        self.assertEqual(accepted_plain(plain), 42)
        with self.assertRaises(AssertionError):
            accepted_plain(SUMMARY)
        bad = "con-leche: checking: 179968 declarations\nLVIITypeCheck17Forward"
        self.assertEqual(rejected(bad), "LVIITypeCheck17Forward")
        for insufficient in [
            bad.replace("17", "18"),
            bad + "\n" + plain,
            bad.splitlines()[0],
        ]:
            with self.assertRaises(AssertionError):
                rejected(insufficient)

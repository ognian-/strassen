import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from composition.lvii_pilot.gln import conversion as cnv
from composition.lvii_pilot.gln import interface as ifc


class Interface(unittest.TestCase):
    def test_exact_exception_for_binder_info(self):
        tree = cnv.Trees()
        app0 = tree.node(("bvar", 0))
        app1 = tree.node(("bvar", 1))
        decl = tree.node(("const", ("F",), ()))
        a = tree.node(("forallE", "default", decl, app0))
        b = tree.node(("forallE", "implicit", decl, app0))
        others = [
            tree.node(("lam", "implicit", decl, app0)),
            tree.node(("forallE", "implicit", decl, app1)),
            tree.node(("forallE", "implicit", app0, decl)),
        ]
        outer = [tree.node(("app", decl, t)) for t in (a, b, *others)]
        keys = ifc.binder_equivalence(tree)
        self.assertNotEqual(a, b)
        self.assertEqual(keys[outer[0]], keys[outer[1]])
        self.assertEqual(len({keys[x] for x in outer}), 4)
        self.assertEqual(tree.changes(outer[0], outer[1])[0]["left"], "forallE default")

    def test_mutual_package(self):
        rows = "1\taxiom\tP\t\t\n2\ttypes\tT\t1\t\n3\ttypes\tU\t1\t\n4\tctors\tT.x\t2\t\n5\tctors\tU.w\t3\t\n6\trecs\tT.rec\t2,4\t\n7\trecs\tU.rec\t3,5\t\n8\tthm\tHidden\t1\t\n9\tdef\tf\t2\t1\n10\tthm\tQ\t9\t8\n"
        with TemporaryDirectory() as d:
            f = Path(d) / "small.tsv"
            f.write_text(rows)
            graph = ifc.graph(f)
        small = ifc.closure(graph, ["Q"], False)
        large = ifc.closure(graph, ["Q"], True)
        self.assertEqual(set(small), {"f", "T", "Q", "P"})
        self.assertEqual(set(large) - set(small), {"U", "T.x", "U.w", "U.rec", "T.rec"})
        self.assertNotIn("Hidden", large)
        self.assertEqual(
            ifc.digest(large), ifc.digest(ifc.closure(graph, ["T", "Q"], True))
        )

    def test_reject_cross_package(self):
        with TemporaryDirectory() as d:
            f = Path(d) / "bad.tsv"
            f.write_text("1\tctors\tT.x\t\t\n")
            with self.assertRaises(AssertionError):
                ifc.graph(f)

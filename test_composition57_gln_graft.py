import json
import unittest

from composition.lvii_pilot.gln.client import graft as g


class Client(unittest.TestCase):
    def setUp(self):
        names = ["SolubleTowers.tPc", g.STEP, "SolubleTowers.M.I", g.ORIGINAL]
        self.names = {n: (i + 1, "thm") for i, n in enumerate(names)}
        self.rows = [{"ie": i, "const": {"name": i + 1, "us": []}} for i in range(4)]

        def apply(i, args):
            for x in args:
                self.rows.append({"ie": len(self.rows), "app": {"fn": i, "arg": x}})
                i = len(self.rows) - 1
            return i

        self.old = apply(1, [2, 3, 2, 2, 3, 3])
        self.goal = apply(0, [3, 3, self.old, 2, 2, 2, 2, 2])

    def test_seek(self):
        data = b'{"meta":{}}\n'
        for i, z in enumerate(self.rows):
            data += (
                json.dumps(z, sort_keys=(i % 2 == 0), separators=(",", ":")).encode()
                + b"\n"
            )
            data += b'{"in":123}\n' * (1 + i % 3)
        for i, row in enumerate(self.rows):
            self.assertEqual(g.expr_at(data, i, len(data)), row)
        with self.assertRaises(ValueError):
            g.expr_at(data, len(self.rows), len(data))

    def test_drop_exactly_one_argument(self):
        read = self.rows.__getitem__
        end = g.replace_call(
            read, self.rows.append, len(self.rows) - 1, self.names, self.goal, 47
        )
        self.assertEqual(end, len(self.rows) - 1)
        head, args = g.spine(read, end)
        self.assertEqual(head, 0)
        self.assertEqual(args[:2] + args[3:], [3, 3, 2, 2, 2, 2, 2])
        inner, new_args = g.spine(read, args[2])
        self.assertEqual(new_args, [2, 2, 2, 3, 3])
        self.assertEqual(self.rows[inner]["const"], {"name": 47, "us": []})
        self.assertEqual(g.spine(read, self.old)[1], [2, 3, 2, 2, 3, 3])

    def test_wrong_lemma(self):
        self.rows[3]["const"]["name"] = 29
        with self.assertRaises(AssertionError):
            g.replace_call(
                self.rows.__getitem__,
                self.rows.append,
                len(self.rows) - 1,
                self.names,
                self.goal,
                47,
            )

    def test_consumers(self):
        for x, t in ((g.STEP, g.ALT), (g.GSTEP, g.GALT), (g.QSTEP, g.QALT)):
            self.assertEqual(g.target_name({x: 1}), x)
            self.assertIn(t, g.additions_for(x))
        self.assertEqual(
            g.target_name({g.STEP: 1, g.ORIGINAL: 1, g.USE: 1, g.ROOT: 1}), g.USE
        )
        with self.assertRaises(AssertionError):
            g.target_name({g.STEP: 1, g.USE: 1, g.ROOT: 1})

    def test_source_pins(self):
        from pathlib import Path

        from composition.lvii_pilot.gln.client import other, prepare, single

        repo = Path.home() / "github" / "gln"
        if not (repo / prepare.SOURCE).is_file():
            self.skipTest("local pinned clone unavailable")
        code = single.single(repo)
        self.assertIn("D.single_target fresh", code)
        self.assertIn("exists_char_single_order", code)
        self.assertIn("exists_char_pair_ramified", code)
        self.assertNotIn("exists_char_conj_ratio", code)
        self.assertNotIn("hS :", code.replace("_hS :", ""))
        self.assertNotIn("sorry", code)
        for code in (prepare.prepare(repo), other.other(repo)):
            self.assertNotIn("exists_heckePair", code)
            self.assertNotIn("algebraicTwistSeparation_holds", code)
            self.assertEqual(code.count("D.axis_target "), 1)
            self.assertIn("mkU hM", code)
            self.assertIn("mkR hM", code)
            self.assertNotIn("@@FRESH@@", code)
            self.assertNotIn("sorry", code)

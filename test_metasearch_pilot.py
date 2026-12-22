"""The finite assessment can be checked without a Larch3 installation."""

from collections import Counter
import json
import unittest

from composition.metasearch_pilot import (
    ARCHIVE,
    WORDS,
    MARK,
    analyze,
    marked,
    win,
    retag,
    swap,
)


class MetaSearchPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads(ARCHIVE.read_text())
        cls.panel = data["projection"]
        cls.r = data["result"]
        cls.masks = [int(m, 16) for m in cls.panel["masks"]]
        cls.native = cls.panel["rows"]

    def test_replay(self):
        self.assertEqual(self.r, json.loads(json.dumps(analyze(self.panel))))
        self.assertEqual(self.r["feasible"], 3360)
        self.assertEqual(self.r["costs"]["attempts"], [448, 1680])
        a, b = self.r["families"]
        self.assertEqual(a, self.r["normalized"])
        self.assertEqual(len(a), 14)
        self.assertEqual(b, [i for i in WORDS if WORDS[i][-1] == 3])
        for i in a:
            self.assertEqual(WORDS[i][-2:], (3, 0))
            self.assertEqual(retag(i, 3), i + 1)
        self.assertEqual(
            [g for t, g in self.r["costs"]["nominal"][2]],
            [g for t, g in self.r["costs"]["joins"][2]],
        )
        for name, levels in [
            ("nominal", [2128, 2408, 2548, 2688]),
            ("joins", [1872, 2152, 2292, 2432]),
        ]:
            self.assertEqual(
                [(t, len(g)) for t, g in self.r["costs"][name][2]],
                list(zip(levels, [14, 10, 4, 1])),
            )

    def test_disjoint_rejections(self):
        rows = {(mode, j): self.masks[k] for mode, j, k, *_ in self.native}
        self.assertEqual(len(set(rows.values())), 37)
        used = set()
        subset = {("palette", j) for j in [201, 162, 12, 14, 15]}
        for a, b, n, j in [
            (62, 373, 5, 201),
            (10, 181, 5, 162),
            (3, 10, 10, 12),
            (1, 10, 10, 14),
            (155, 181, 81, 15),
        ]:
            miss = {x for x, v in rows.items() if not (win(v, a) or win(v, b))}
            self.assertFalse(used & miss)
            self.assertEqual(len(miss), n)
            self.assertEqual(miss & subset, {("palette", j)})
            used.update(miss)
        self.assertFalse(all(win(v, 712) or win(v, 711) for v in rows.values()))

    def test_choice(self):
        tally = Counter()
        self.assertIsNone(marked(list(range(6))))
        for mode, box, k, d, ban in self.native:
            digits = list(range(6))
            digits[d] = MARK
            selected = marked(digits)
            self.assertEqual(selected, retag(9, d))
            self.assertEqual(selected, 9 if win(self.masks[k], 9) else 10)
            self.assertTrue(win(self.masks[k], selected))
            tally[selected] += 1
            rest = 63
            for j in WORDS[selected]:
                rest ^= 1 << j
                self.assertNotIn(rest, ban)
        self.assertEqual(tally, {9: 168, 10: 140})
        self.assertEqual(self.r["completed"][0], [[4, 128], [6, 180]])
        self.assertEqual(self.r["references"][0], [9, 10, 448, 2128, 1872, 320])
        self.assertEqual(self.r["distinct_responses"], 2)

    def test_expanded_panel(self):
        for name, rows in self.panel["controls"].items():
            self.assertEqual(len(rows), 308)
            self.assertEqual([q[:2] for q in rows], [q[:2] for q in self.native])
            if name == "combined":
                self.assertEqual(
                    sum(
                        bool(win(self.masks[k], 9) or win(self.masks[k], 10))
                        for m, b, k, d, n in rows
                    ),
                    299,
                )
                for m, b, k, d, n in rows:
                    self.assertGreaterEqual(d, 0)
                    self.assertTrue(win(self.masks[k], retag(9, d)))
        self.assertEqual(
            sum(t["same_named_tree"] for t in self.panel["audit"].values()), 113
        )
        self.assertEqual(
            sum(t["same_price_vector"] for t in self.panel["audit"].values()), 238
        )

    def test_tree_control(self):
        skipped = self.r["closure"]
        self.assertEqual(skipped["tl_only"], [5, 1, 17424, 17424])
        self.assertEqual(sum(v[2] for v in skipped.values()), 19516)

    def test_cells(self):
        a, b, c, d = self.r["shared"]["faces"]
        self.assertEqual([len(q) - 1 for q in (c, a, b, d)], [4, 6, 6, 6])
        # Each successive polygon meets the old disk in one proper boundary arc.
        edges = Counter()
        vertices = set()
        for q, arc in zip([c, a, b, d], [[], [9, 129], [15, 135], [51, 9, 15, 75]]):
            self.assertEqual(vertices & set(q), set(arc))

            def sides(path):
                return {tuple(sorted(e)) for e in zip(path, path[1:])}

            self.assertEqual(set(edges) & sides(q), sides(arc))
            self.assertTrue(all(edges[e] == 1 for e in sides(arc)))
            edges.update(sides(q))
            vertices.update(q)
        self.assertEqual(len(edges), 17)
        self.assertEqual(set(edges), set(map(tuple, self.r["shared"]["edges"])))

    def test_alternative_banks(self):
        transfer = self.r["transfer"]
        self.assertEqual(transfer["combined"]["universal"], self.r["normalized"])
        for mode, box, k, d, _ in self.panel["controls"]["carriers"]:
            if box == 42:
                self.assertEqual(d, 0)
                self.assertFalse(win(self.masks[k], 9) or win(self.masks[k], 10))
                self.assertTrue(win(self.masks[k], 1))
        wall = self.r["wall"]
        self.assertEqual(wall["front"], [[0, 0, 2], [10, 3, 0]])
        self.assertEqual(sum(n for v, n in wall["losses"]), 720)
        self.assertEqual(wall["tie"]["counts"], [30, 43, 15, 1])
        self.assertEqual(wall["tie"]["betti"], [[1, 14], [1, 0, 1], [1, 0, 0, 0]])
        # Verify the six independent crossing edges and both hexagonal caps.
        (prism,) = wall["tie"]["volumes"][0]
        self.assertEqual(
            set(prism), {x for a, j, b in wall["switches"] for x in (a, b)}
        )
        for a in prism:
            self.assertEqual({j for j in range(5) if swap(a, j) in prism}, {0, 1, 3})
            for j in (0, 1):
                self.assertEqual(swap(swap(a, j), 3), swap(swap(a, 3), j))
        self.assertEqual(len(set(prism)), 12)


if __name__ == "__main__":
    unittest.main()

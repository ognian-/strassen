"""Replay the literal walks and the warning partitions without searching again."""

import json
from itertools import combinations, pairwise
from pathlib import Path
from unittest import TestCase

BASE = Path(__file__).parent / "artifacts/campaign61"


def load(name):
    return json.loads((BASE / f"issued_{name}.json").read_text())


class Issued(TestCase):
    def test_calendar(self):
        from composition.sixty.sphere import signature, sphere

        a, _, _, _, D, _, _, _, z = sphere()

        def verify(paths, i, j):
            # Count full rank and include every position in some dependency.
            basis = {}
            covered = 0
            for k, path in enumerate(paths):
                self.assertFalse(i in path or j in path)
                self.assertTrue(all(y in a[x] for x, y in pairwise([*path, path[0]])))
                x = signature(path, D) & (z[i] | z[j])
                mask = 1 << k
                while x:
                    bit = x & -x
                    if bit not in basis:
                        basis[bit] = x, mask
                        break
                    u, v = basis[bit]
                    x ^= u
                    mask ^= v
                if not x:
                    covered |= mask
            self.assertEqual(len(basis), 14 if j in a[i] else 16)
            self.assertEqual(covered, (1 << len(paths)) - 1)
            return sum(map(len, paths))

        w = load("walks")
        n = load("nine")
        t = load("twelve")
        fixed = load("final")["result"]["improved"]["paths"]
        for item in (w, n, t):
            self.assertEqual(item["prefix"], fixed[: len(item["prefix"])])
        self.assertEqual([len(p) for p in fixed[:12]], [28] * 12)
        self.assertGreaterEqual(min(map(min, fixed)), 15)
        allpairs = set(combinations(range(15), 2))
        bills = {k: {} for k in range(1, 13)}

        def add(k, i, j, tail):
            self.assertLessEqual(len(tail) + k, 17)
            bills[k][i, j] = verify(fixed[:k] + tail, i, j)

        for row in w["rows"]:
            for key in ("adjacent", "separate"):
                for i, j, tail in row[key]:
                    add(row["n"], i, j, tail)
        for k, i, j, tail in n["rows"]:
            add(k, i, j, tail)
        for i, j, tail in t["rows"]:
            add(12, i, j, tail)
        for k, byhole in bills.items():
            self.assertEqual(set(byhole), allpairs)
            self.assertEqual(max(byhole.values()), 102 + 22 * k)
        for i, j in allpairs:
            self.assertEqual(verify(fixed, i, j), 656)
        outer = load("outer")
        self.assertEqual({(i, j) for i, j, *_ in outer["insured"]}, allpairs)
        for i, j, cost, _, ids in outer["insured"]:
            paths = [outer["used"][str(k)] for k in ids]
            self.assertGreaterEqual(min(map(min, paths)), 15)
            self.assertEqual(verify(paths, i, j), cost)
            self.assertEqual(cost, 150 if i == 0 else 124 if j in a[i] else 144)
        self.assertEqual(load("obstruction")["passing"], [])
        self.assertEqual(len(load("obstruction")["hits"]), 16)

    def test_warnings(self):
        c = load("cells")
        self.assertEqual([n.bit_length() for n in c["letters"]], [28, 15])
        self.assertEqual((len(c["medium"]), len(c["local"])), (17, 34))
        for mesh in ("medium", "local"):
            self.assertEqual(c[mesh][-1], 900000)
            self.assertTrue(all(x < y for x, y in pairwise([600000, *c[mesh]])))
        p = load("pivot")
        self.assertGreater(p["lower"][1] / p["scale"], 2.4507)
        f = load("family")
        self.assertEqual(len(f["cells"]), len(f["bands"]))
        self.assertTrue(all(a[1] == b[0] for a, b in pairwise(f["bands"])))

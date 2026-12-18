"""Checks on the archived search, including a separate Kruskal certificate reader."""

import json
import subprocess
from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition import parsimony as p
from composition.campaign7 import ARCHIVE
from composition.geometry import basis, evaluate, outer, span
from composition.lift import coefficients, support
from composition.recovery import SHAPE, TARGET
from composition.seven import (
    boxes,
    dense,
    execution,
    fibres,
    forest,
    geometry,
    orbit,
    trees,
    windows,
)
from composition.six import boxes as vi
from composition.six.steiner import normalize


def saved(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


def freeze(x):
    return tuple(map(freeze, x)) if isinstance(x, list) else x


class MatrixTests(TestCase):
    def test_extensions(self):
        # Enumerate every possible extra rank-one direction in small 3x3 spaces.
        # Compare with the C++ cut routine in independent unit coordinates.
        driver = r"""
#define COMPOSITION_WINDOW_LIBRARY
#include "windows.cpp"
int main() {
    U a[23][3]={};
    for(int j=0;j<9;j++){
        a[j][1]=1<<(j/3);
        a[j][2]=1<<(j%3);
    }
    Cut cut;
    cut.init(a,0);
    int n;
    while(std::cin>>n){
        Basis b;
        for(int i=0;i<n;i++){U x;std::cin>>x;b.add(x);}
        std::cout << cut.test(b,n+1) << "\n";
    }
}
"""
        rng = Random(708)
        pts = {outer(i, j, 3) for i, j in product(range(1, 8), repeat=2)}
        cases = []
        for _ in range(500):
            rows = basis(rng.sample(range(1, 512), rng.randrange(2, 7)))
            w = set(span(rows))
            ok = any(
                len(basis(x for x in pts if x in w or x ^ z in w)) == len(rows) + int(z not in w)
                for z in pts
            )
            cases.append((rows, ok))
        data = "".join(" ".join(map(str, [len(row), *row])) + "\n" for row, _ in cases)
        with TemporaryDirectory() as d:
            exe = Path(d) / "cuts"
            subprocess.run(
                [
                    "g++",
                    "-std=c++17",
                    "-I",
                    Path(windows.__file__).parent,
                    "-x",
                    "c++",
                    "-",
                    "-o",
                    exe,
                ],
                input=driver,
                text=True,
                check=True,
            )
            codes = list(map(int, subprocess.check_output([exe], input=data, text=True).split()))
        self.assertTrue({0, 3, 4, 5} <= set(codes))
        self.assertEqual([x == 0 for x in codes], [ok for row, ok in cases])

    def test_slots(self):
        a = saved("matrix")
        count = 0
        for name, h in windows.originals():
            for walk in a[name]["escaped"]:
                v = list(h)
                for step in walk["path"]:
                    for i, t in zip(step["slots"], step["terms"]):
                        v[i] = freeze(t)
                    self.assertEqual(coefficients(SHAPE, v), TARGET)
                self.assertEqual(len(set(map(support, h)) - set(map(support, v))), 10)
            for record in [a[name]["original"]] + [r["result"] for r in a[name]["escaped"]]:
                count += 1
                self.assertEqual(sum(r[2] for r in record["counts"]), comb(23, 9))
                self.assertEqual(record["stats"]["bases"], 0)
                self.assertTrue(all(x.bit_count() == 9 for x in record["extensions"]))
        self.assertEqual(count, 10)

    def test_common_probes(self):
        saved_cases = saved("contact")
        for r in saved_cases.values():
            self.assertEqual(json.loads(json.dumps(fibres.analyse(r["tensor"]))), r)
            if r["probe"]:
                self.assertEqual(len(r["probe"]["factors"]), 2)
                for values in r["residues"]:
                    self.assertEqual((r["target"] - sum(values)) % 8, 4)
            else:
                self.assertEqual(len(r["orbits"]), 1)
                self.assertEqual(len(set(x["mask"] for x in r["by_presentation"])), 2)

    def test_orbit(self):
        r = orbit.orbit()
        self.assertEqual(min(r["total"]), 62)
        self.assertEqual(sum(r["total"].values()), 28**3)
        # Reconstruct a transformed multiplication, preserving individual slots.
        host = dict(windows.originals())["laderman"]
        x, y, z = (1, 3, 7), (2, 6, 7), (3, 4, 5)
        transforms = ((x, y), (orbit.dual(y), z), (orbit.dual(x), orbit.dual(z)))
        terms = [
            tuple(
                next(iter(orbit.transform([a], s, t)))
                for a, (s, t) in zip(support(row), transforms)
            )
            for row in host
        ]
        self.assertEqual(evaluate(SHAPE, terms), sum(v << j for j, v in enumerate(TARGET)))

    def test_ternary(self):
        rows = list(product((-1, 0, 1), repeat=3))
        t = ((0, 1), 2)

        def brute(x, y, z):
            return min(
                abs(a) + abs(a - b) + abs(b - x) + abs(b - y) + abs(a - z)
                for a, b in product((-1, 0, 1), repeat=2)
            )

        for r in rows:
            self.assertEqual(forest.states(t, r)[1][0], brute(*r))
        self.assertEqual(
            forest.spectrum(rows[::4], t),
            [
                sum(brute(x, s * y, t * z) for x, y, z in rows[::4])
                for t, s in product((1, -1), repeat=2)
            ],
        )
        self.assertEqual(len(forest.trees(31)), 105)

    def test_live_programs(self):
        out = saved("compiler")["hosts"]
        self.assertEqual([forest.verify(r["forest"]) for r in out.values()], [84, 74, 78, 70])
        self.assertEqual([forest.verify(r["dag"]) for r in out.values()], [73, 62, 71, 66])


def kruskal(d, points, root, other, g):
    """Minimum adjusted tour relaxation, optionally prescribing the first edge."""

    def weight(i, j):
        return 8 * d(points[i], points[j]) + g[i] + g[j]

    ids = [i for i in range(len(points)) if i != root]
    if other is None:
        cost = sum(sorted(weight(root, i) for i in ids)[:2])
    else:
        cost = weight(root, other) + min(weight(root, i) for i in ids if i != other)
    component = {x: x for x in ids}
    for v, i, j in sorted((weight(i, j), i, j) for i, j in combinations(ids, 2)):
        a, b = component[i], component[j]
        if a != b:
            cost += v
            for k in ids:
                if component[k] == b:
                    component[k] = a
    return cost - 2 * sum(g)


class PathTests(TestCase):
    def test_certificate(self):
        tally = Counter()
        for case in saved("dense")["cases"]:
            a, b = trees.bare(freeze(case["shape"]))
            d = dense.metric(trees.label(a), trees.label(b))
            code = sorted(normalize(16, x) for x in p.rows(16, case["order"]))
            # Check every representative, including those without a shortlisting record.
            for z in range(32768):
                targets = [z ^ r for r in code]
                if min(targets) != z:
                    continue
                points = list(dict.fromkeys([0, *targets]))
                proof = case["refinements"].get(str(z))
                if not proof:
                    tally["plain"] += 1
                    self.assertGreater(kruskal(d, points, 0, None, [0] * len(points)), 74 * 8)
                    continue
                tally[proof["method"]] += 1
                forced = []
                for edge in proof["edges"]:
                    i, j = edge["pair"]
                    self.assertNotEqual(i, j)
                    cost = kruskal(d, points, i, j, edge["potentials"])
                    self.assertEqual(cost, edge["eighths"])
                    self.assertGreater(cost, 73 * 8)
                    forced.append(tuple(sorted((points[i], points[j]))))
                if proof["method"] == "tour":
                    self.assertGreater(cost, 74 * 8)
                    continue
                self.assertEqual(set(forced), set(combinations(sorted(proof["vertices"]), 2)))
                dist = sum(d(a, b) for a, b in forced)
                self.assertGreater(
                    2 * min(sum(d(x, a) for a in proof["vertices"]) for x in range(32768)), dist
                )
        self.assertEqual(tally, dict(plain=24302, tour=262, median=12))

    def test_graft_metric(self):
        a, b = trees.label(trees.shapes(8)[10]), p.BALANCED
        d = dense.metric(a, b)
        t = trees.label((trees.bare(a), trees.bare(b)))
        rng = Random(704)
        for _ in range(128):
            x, y = rng.sample(range(32768), 2)
            self.assertEqual(d(x, y), p.path_cost(t, x, y))

    def test_optimal_paths(self):
        data = saved("trees")
        self.assertEqual(len(data), 23)
        self.assertEqual(Counter(r["minimum"] for r in data), {12: 1, 13: 4, 14: 12, 15: 6})
        for row in data:
            self.assertEqual(sum(row["prices"].values()), 480)
            for r in row["schedules"]:
                self.assertEqual(len(r["moves"]), row["minimum"])
                p.replay(8, r["order"], r["center"], r["moves"])
        held = [r for r in data if not r["pilot"]]
        self.assertEqual(
            [sum(bool(r[k]["optimal"]) for r in held) for k in ("unary", "near")], [13, 19]
        )

    def test_faces(self):
        r = saved("geometry")["rotations"]
        self.assertEqual(r["relations"]["faces"], {"4": 990, "5": 495})
        self.assertEqual(r["relations"]["tiles"]["8"]["rank"], 0)
        self.assertEqual(r["relations"]["tiles"]["7"]["commutator"]["pair"], [13, 14])
        a, b = r["equal_example"]["trees"]
        self.assertIn(freeze(b), geometry.rotations(freeze(a)))
        x, y = [p.clades(t)[:-1] for t in (a, b)]
        self.assertNotEqual(p.change_polynomials(8, x), p.change_polynomials(8, y))
        self.assertEqual([set(r) for r in p.graph(8, x)], [set(r) for r in p.graph(8, y)])


class ExecutionTests(TestCase):
    def test_updates(self):
        requests = [((i, i + 1), (0, 1), (0, 1)) for i in range(8)]
        index = boxes.Maximum(requests)
        rng = Random(710)
        for target in [[0] * 729, [1] * 729] + [
            [rng.randrange(-2, 3) for _ in range(729)] for _ in range(20)
        ]:
            check = vi.maximum_only(target, requests)
            actual = index.query(target, requests)
            for k in ("atom", "winner", "score"):
                self.assertEqual(check[k], actual[k])

    def test_carry(self):
        for d, r in saved("execution")["polynomials"].items():
            state = execution.carry(int(d), r["panels"])
            self.assertEqual(state, r["state"])
            for k in ("arithmetic", "eml"):
                g = r["panels"][0]["graphs"]
                self.assertEqual(
                    state[k + "_carry"],
                    g["init"][k]["shared"] + 95 * g["step"][k]["shared"] + g["last"][k]["shared"],
                )
        for r in saved("execution")["transfer"]:
            self.assertEqual(
                r["costs"]["width"]["width"], min(v["width"] for v in r["costs"].values())
            )

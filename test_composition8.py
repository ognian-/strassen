"""Independent finite checks and saved-witness replays for Campaign VIII."""

import json
import subprocess
from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.campaign8 import ARCHIVE
from composition.eight import corrections, execution, legal, matrix, sixteen, transport
from composition.geometry import basis, outer, span
from composition.planes import _coset
from composition.seven.forest import verify
from composition.seven.trees import Program
from composition.seven.windows import SHAPE, evaluate, minimum_recipes, support
from test_composition7 import kruskal


def saved(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


class RankTests(TestCase):
    def test_slack_two(self):
        # Exhaust outside pairs of rank-one points on random 3x3 spaces.
        driver = r"""
#define COMPOSITION_PLANE_LIBRARY
#include "planes.cpp"
int main(){
    int n;
    while(std::cin>>n){
        Counts stats;
        std::vector<Matrix> p;
        for(int i=0;i<n;i++){
            int v;std::cin>>v;
            p.push_back(outer(1,v&7)|outer(2,(v>>3)&7)|outer(4,v>>6));
        }
        std::cout<<fits(p,stats)<<"\n";
    }
}
"""
        rng = Random(81)
        spaces = [
            sorted(basis(rng.sample(range(1, 512), rng.randrange(2, 7))), reverse=True)
            for i in range(90)
        ]
        pts = {outer(i, j, 3) for i, j in product(range(1, 8), repeat=2)}

        def brute(p):
            inside = set(span(p))
            keys = sorted(set(_coset(x, p) for x in pts) | {0})
            for a, b in combinations(keys, 2):
                allowed = {0, a, b, a ^ b}
                trial = basis(x for x in pts if _coset(x, p) in allowed)
                if len(trial) == len(basis([*trial, *p])):
                    return True
            return len(basis(pts & inside)) == len(p)

        with TemporaryDirectory() as d:
            exe = Path(d) / "planes"
            subprocess.run(
                [
                    "g++",
                    "-std=c++17",
                    "-I",
                    Path(matrix.__file__).parent,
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
            data = "".join(" ".join(map(str, [len(p), *p])) + "\n" for p in spaces)
            observed = list(map(int, subprocess.check_output([exe], input=data, text=True).split()))
        self.assertEqual(set(observed), {0, 1})
        self.assertEqual(observed, [brute(p) for p in spaces])

    def test_fano(self):
        rng = Random(82)
        hits = Counter()
        for i in range(120):
            space = sorted(basis(rng.sample(range(1, 512), rng.randrange(1, 5))), reverse=True)
            candidates = rng.sample(range(1, 512), 10)
            tab = defaultdict(list)
            for x in candidates:
                tab[_coset(x, space)].append(x)
            got, _ = matrix.fano(tab, len(space))
            expected = any(
                len(basis([*v, *space])) == len(basis(v))
                for v in combinations(candidates, len(space) + 3)
            )
            self.assertEqual(got, expected)
            hits[got] += 1
        self.assertEqual(len(hits), 2)

    def test_coverage(self):
        rows = saved("matrix")
        n = 0
        for name, h in matrix.hosts():
            matrix.encode(h)
            n += 1
            r = rows[name]
            self.assertEqual(sum(v for i, k, v in r["counts"]), comb(23, 10))
            self.assertEqual(r["catalogue"]["completed"], 0)
            self.assertEqual(sum(v for i, k, v in r["counts"] if not k), len(r["three_spaces"]))
            if name == "courtois-bard-hulme":
                # All three cuts have rank seven. Cross-check a window
                # surviving VII's filters with independent basis enumeration.
                mask = 19389
                t = evaluate(SHAPE, tuple(support(x) for i, x in enumerate(h) if mask >> i & 1))
                self.assertEqual([len(basis(x)) for x in matrix.unfold(SHAPE, t)], [7] * 3)
                self.assertIsNone(next(minimum_recipes(SHAPE, t, 9), None))
        self.assertEqual(n, 10)
        self.assertEqual(sum(len(x["three_spaces"]) for x in rows.values()), 56)


class TransportTests(TestCase):
    def test_edge_and_loop(self):
        for r in saved("transport").values():
            rows, sys, adj = transport.load_fibre(r["tensor"])
            self.assertEqual(adj, r["adjacency"])
            self.assertEqual([x["witnesses"] for x in r["edges"]], [0, 4096, 4096])
            self.assertEqual(len(r["cycles"]), 25)
            self.assertEqual(sum(c["local"]["rank"] > 0 for c in r["cycles"]), 8)
            self.assertFalse(any(c["flat"]["rank"] for c in r["cycles"]))
            for label, s in zip(r["vertices"], sys):
                p = r["transported"][label]
                self.assertEqual((p & transport.pack(s.rhs)).bit_count() % 2, 1)
                self.assertTrue(
                    all((p & transport.pack(x)).bit_count() % 2 == 0 for x in s.columns)
                )
            self.assertEqual(json.loads(json.dumps(transport.analyse(r["tensor"]))), r)


class CompilerTests(TestCase):
    def test_corrections(self):
        r = saved("compiler")
        self.assertEqual(len(r), 13)
        signatures = {k: corrections.orbit_signature(h) for k, h in corrections.variants()}
        self.assertEqual(len(set(signatures.values())), 13)
        for k, case in r.items():
            self.assertEqual(json.loads(json.dumps(signatures[k])), case["pair_ranks"])
            self.assertEqual(sum(n for ranks, n in case["pair_ranks"]), comb(23, 2))
            self.assertEqual(verify(case["stages"]), case["after"])
            self.assertLess(case["after"], case["before"])
            for stage in case["stages"]:
                self.assertEqual(
                    sum(n - 1 for _, j, n, v in stage["corrections"]),
                    stage["before"] - stage["after"],
                )
        self.assertEqual(r["laderman"]["after"], 62)
        # Three apparent pairs compete for a single occurrence.
        self.assertEqual(
            corrections.allocate([(1, 2), (1, 3), (2, 3)], {1: (1, 2, 3), 2: (-1, -2, -3)})[0], 1
        )


def check(test, w):
    n = len(w["order"])
    prog = Program(n)
    prog.ops = w["ops"]
    prog.outputs = w["outputs"]
    test.assertEqual(len(prog.ops), n + w["core"])
    prog.check()


class WalshTests(TestCase):
    def test_eight(self):
        a = saved("legal")
        self.assertEqual(a["configurations"], 5563)
        self.assertEqual(sum(sum(row.values()) for k, i, row in a["counts"]), 2670240)
        ps = list(legal.placements())
        self.assertEqual(len(a["samples"]), 24)
        for case in a["samples"]:
            check(self, case["best"])
            if "saving" in case:
                self.assertEqual(case["saving"]["dead"], 0)
                check(self, case["saving"])
        for i in (0, 5, 12, 22):
            r = a["samples"][i]
            j = 41 + i
            self.assertEqual(legal.schedule(r["config"], ps[j][0])["core"], r["prices"][j])

    def test_equal_margins(self):
        samples = saved("legal")["samples"]
        ps = list(legal.placements())
        for cfg, a, b, expected in [
            ([10, 0, [1, 16, 1]], 129, 257, [(25, 19, -133), (24, 19, -137)]),
            ([0, 0, [2, 8, -1]], 233, 329, [(24, 19, -156), (25, 19, -156)]),
        ]:
            costs = next(r["prices"] for r in samples if r["config"] == cfg)
            r, s = legal.records(cfg, [ps[a], ps[b]], [costs[a], costs[b]])
            self.assertEqual(r[:3], s[:3])
            self.assertEqual([r[3], s[3]], expected)
            for i in (a, b):
                self.assertEqual(legal.schedule(cfg, ps[i][0])["core"], costs[i])

    def test_regions_solver(self):
        # Exhaust the optional vertices on small connected graphs. This
        # bypasses both the shortest-path and subset recurrences.
        driver = r"""
#define COMPOSITION_REGIONS_LIBRARY
#include "regions.cpp"
int main() {
    int m;
    while (std::cin >> m) {
        Graph g(10);
        for(int i=0; i<m; i++) {
            int a,b;
            std::cin >> a >> b;
            g[a].push_back(b);
            g[b].push_back(a);
        }
        Path path;
        std::cout << price(g, {1,2,3,4}, &path) << "\n";
    }
}
"""
        rng = Random(87)
        expected = []
        data = []
        for _ in range(80):
            edges = {(rng.randrange(i), i) for i in range(1, 10)}
            edges.update(rng.sample(list(combinations(range(10), 2)), rng.randrange(12)))
            data.append(" ".join(map(str, [len(edges), *(x for e in edges for x in e)])))

            def connected(vertices):
                seen = {0}
                while True:
                    before = len(seen)
                    for a, b in edges:
                        if a in vertices and b in vertices and (a in seen or b in seen):
                            seen.update((a, b))
                    if len(seen) == before:
                        return vertices == seen

            expected.append(
                next(
                    4 + i
                    for i in range(6)
                    for rest in combinations(range(5, 10), i)
                    if connected(set(range(5)) | set(rest))
                )
            )
        with TemporaryDirectory() as d:
            exe = Path(d) / "regions"
            subprocess.run(
                [
                    "g++",
                    "-std=c++17",
                    "-I",
                    Path(sixteen.__file__).parent,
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
            out = subprocess.check_output([exe], input="\n".join(data), text=True)
        self.assertEqual(list(map(int, out.split())), expected)

    def test_sixteen(self):
        count = Counter()
        for r in saved("sixteen"):
            check(self, r["best"])
            setup, moves = sixteen.describe(r["y"], r["patch"])
            self.assertEqual(sum(r["lower"].values()), 2048)
            self.assertEqual(
                sum(v for k, v in r["lower"].items() if int(k) <= 53), len(r["proofs"])
            )
            _, d = sixteen.metric(r["y"], moves)
            for k, proof in r["proofs"].items():
                ts = [int(k) ^ v for v in sixteen.CODE]
                count[proof["method"]] += 1
                if proof["method"] == "regions":
                    self.assertTrue(
                        all(d(x, y) == d(x, 0) + d(0, y) for x in ts[:8] for y in ts[8:])
                    )
                    check(self, proof["circuit"])
                    self.assertEqual(proof["circuit"]["core"], sum(proof["costs"]) + setup)
                    self.assertEqual(proof["circuit"]["core"], 57)
                    self.assertEqual(proof["circuit"]["z"], int(k))
                    self.assertEqual(proof["circuit"]["dead"], 0)
                else:
                    pts = list(dict.fromkeys([0, *[0 if x == r["y"] else x for x in ts]]))
                    for cert in proof["edges"]:
                        n = kruskal(d, pts, *cert["pair"], cert["potentials"])
                        self.assertEqual(n, cert["eighths"])
                        self.assertGreater(n, (53 - setup) * 16)
        self.assertEqual(count, {"tour": 588, "regions": 4})


class ExecutionTests(TestCase):
    def test_weighted_transform(self):
        rng = Random(83)
        for m in range(1, 9):
            h = [rng.randrange(100) for _ in range(1 << m)]
            self.assertEqual(
                execution.survivor(h),
                [sum(n for f, n in enumerate(h) if f & s == 0) for s in range(len(h))],
            )
        for r in saved("execution"):
            self.assertEqual(r["model"]["cost"], min(v["ns"] for v in r["costs"].values()))
            self.assertEqual(r["model"]["groups"], 35)

    def test_yields(self):
        for r in saved("primes"):
            for data in r["selected"].values():
                self.assertLessEqual(data["hits"], r["oracle"])
                self.assertEqual(len(set(data["constants"])), 16)
                self.assertGreater(data["divisions"], 0)

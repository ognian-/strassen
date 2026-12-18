"""Independent finite checks and saved-circuit replays for Campaign X."""

import json
from collections import Counter
from itertools import product
from math import comb
from pathlib import Path
from random import Random
from string import ascii_lowercase
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.campaign10 import ARCHIVE
from composition.eight import matrix as old
from composition.eight import transport as t
from composition.geometry import basis, evaluate, indices, outer, unfold
from composition.seven.forest import verify
from composition.ten import digits, execution, matrix, transport, walsh
from test_composition7 import kruskal
from test_composition8 import check


def saved(k):
    return json.loads((ARCHIVE / (k + ".json")).read_text())


def cpp(driver, rows):
    data = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    with TemporaryDirectory() as d:
        path = Path(d) / "driver"
        run(
            [
                "g++",
                "-std=c++17",
                "-O2",
                "-I",
                Path(matrix.__file__).parent,
                "-x",
                "c++",
                "-",
                "-o",
                path,
            ],
            text=True,
            input=driver,
            check=True,
        )
        return check_output([path], input=data, text=True).splitlines()


class RankTests(TestCase):
    def test_forced_line(self):
        # Supply known covers with eleven independent matrices. Deliberately
        # put the eight slices in random linear combinations of those points.
        driver = r"""
#define LINES_LIBRARY
#include "lines.cpp"
int main(){
  int n;
  while(std::cin>>n){
    Cut c;
    c.cache.resize(1<<n);
    for(int i=0;i<n;++i){
      U a,x,y;
      std::cin>>a>>x>>y;
      c.companion[i]=outer(x,y);
      for(int j=0;j<8;++j)c.slot[j]|=((a>>j)&1)<<i;
    }
    Basis b=c.basis((1u<<n)-1);
    FamilyTest check(c,b);
    long long k=0;
    bool yes=check.possible(k);
    std::cout<<check.forced()<<" "<<yes<<" "<<k<<"\n";
  }
}
"""
        rng = Random(1001)
        rows = []
        while len(rows) < 100:
            a = [tuple(rng.randrange(1, 256) for j in range(3)) for i in range(11)]
            if (
                len(basis(x for x, y, z in a)) != 8
                or len(basis(outer(y, z, 9) for x, y, z in a)) != 11
            ):
                continue
            rows.append([11, *sum(a, ())])
        seen = 0
        for line in cpp(driver, rows):
            forced, possible, k = map(int, line.split())
            self.assertTrue(possible)
            self.assertEqual(forced, bool(k))
            seen += forced
        self.assertGreater(seen, 80)

    def test_projection(self):
        # Compare actual projected cuts with VIII's ambient-coordinate
        # search, and challenge the exclusion on known feasible tensors.
        driver = r"""
#define PROJECT_LIBRARY
#include "project.cpp"
int main(){
  int n,budget;
  while(std::cin>>n>>budget){
    Tensor t(n);
    for(auto &row:t)for(auto &x:row)std::cin>>x;
    Workload log;
    std::cout<<(budget==11 ? !classify(t,log) : possible(t,budget,log))<<"\n";
  }
}
"""
        rng = Random(1002)
        data, expected = [], []
        for _ in range(20):
            rows = [tuple(rng.randrange(1, 32) for i in range(3)) for j in range(11)]
            data.append([11, 11, *sum(rows, ())])
            expected.append(True)
        for _ in range(16):
            cuts = unfold((7, 4, 4), rng.getrandbits(112))
            if len(basis(cuts[0])) != 7:
                continue
            rows = [
                (1 << i, 1 << (j // 4), 1 << (j % 4))
                for i, r in enumerate(cuts[0])
                for j in indices(r)
            ]
            data.append([len(rows), 10, *sum(rows, ())])
            cuts = unfold(old.SHAPE, evaluate(old.SHAPE, rows))
            expected.append(old.fano(old.buckets(cuts, 0), 7)[0])
        self.assertEqual(set(expected), {True, False})
        self.assertEqual(list(map(int, cpp(driver, data))), expected)

    def test_coverage(self):
        strata, planes, lines, projected = map(saved, ("strata", "planes", "lines", "matrix"))
        self.assertEqual(len(strata), 13)
        result = Counter()
        for name, host in strata.items():
            n = Counter()
            for key, x in host["ranks"].items():
                n[key[-1]] += x
            self.assertEqual(sum(n.values()), comb(23, 12))
            result.update(n)
            u = planes[name]
            self.assertFalse(u["open"])
            self.assertEqual(u["low"] + u["excluded"], n["9"])
            v = lines[name]
            self.assertEqual(n["8"], v["n"])
            self.assertEqual(sum(v["inside"].values()), v["n"])
            self.assertEqual(len(v["remaining"]), v["inside"].get("4", 0))
            p = projected[name]
            self.assertEqual([x[0] for x in p["8"]], [x[0] for x in v["remaining"]])
            self.assertEqual(len(p["7"]), n["7"])
            self.assertEqual([x[0] for x in p["7"]], host["sample"].get("7", []))
            for m, code, checks, fano, queries in p["7"] + p["8"]:
                self.assertIn(code, (1, 3))
                self.assertEqual(m.bit_count(), 12)
                if code == 3:
                    self.assertEqual(queries, 127)
        self.assertEqual(result, {"7": 307, "8": 722577, "9": 16854130})


class CircuitTests(TestCase):
    def test_joints(self):
        data = saved("compiler")
        self.assertEqual(len(data), 13)
        for row in data.values():
            costs = [row["previous"]]
            for k in ("rewire", "ties", "joint"):
                price = verify([x[k] for x in row["stages"]])
                self.assertEqual(row[k], price)
                self.assertLessEqual(price, costs[-1])
                costs.append(price)
            self.assertLessEqual(costs[-1], row["reference"])
        self.assertEqual(data["smirnov-2"]["joint"], 72)
        self.assertEqual(data["oh-kim-moon-edit"]["joint"], 70)

    def test_walsh(self):
        panels, first, last, audit = map(saved, ("walsh", "cuts", "retry", "audit"))
        self.assertEqual((len(panels), sum(audit)), (54, 5478))
        total = Counter()
        with TemporaryDirectory() as d:
            graph = walsh.w.build(d, "cross")
            for cfg, r, a, b, count in zip(
                walsh.configs(), panels, first, last, audit, strict=True
            ):
                tree, roots, setup, moves = cfg
                self.assertEqual(
                    len(set(walsh.w.p.clades(tree)) - set(walsh.w.p.clades(walsh.w.T))), 1
                )
                self.assertEqual(r["setup"], setup)
                self.assertEqual(sum(r["lower"].values()), 2048)
                self.assertEqual(sum(v for k, v in r["lower"].items() if int(k) <= 55), count)
                self.assertEqual(count, len(a))
                self.assertEqual(set(map(str, r["pending"])), set(a))
                self.assertEqual({z for z, v in a.items() if v[2] <= 55}, set(b))
                for lb, key, price in {**a, **b}.values():
                    self.assertGreaterEqual(setup + lb, 56)
                    self.assertGreaterEqual(key, 0)
                check(self, r["best_live"])
                self.assertEqual(r["best_live"]["dead"], 0)
                total.update(placements=2048, live=r["live"], tours=len(r["proofs"]))
                # Independently recompute the prescribed-edge optima via Kruskal.
                blocks = [tuple(int(z) ^ v for v in walsh.w.CODE) for z in r["proofs"]]
                if not blocks:
                    continue
                raw = walsh.w.invoke(graph, roots, moves, blocks)
                for i, (ts, (value, x, y, g)) in enumerate(
                    zip(blocks, r["proofs"].values(), strict=True)
                ):
                    table = walsh.terminals(walsh.w.matrix(raw, i), roots, ts)
                    cost = kruskal(lambda a, b: table[a][b], list(range(len(table))), x, y, g)
                    self.assertEqual(value, cost)
        self.assertEqual(total, dict(placements=110592, live=1296, tours=29552))

    def test_schedules(self):
        data = saved("execution")
        self.assertEqual(data["orders"]["frozen"], data["orders"]["192"])
        prior = {row for _, _, batch in execution.batches() for row in batch}
        for seed, width, batch in execution.heldout():
            self.assertTrue(prior.isdisjoint(batch))
            prior.update(batch)
            for row in batch[:5]:
                self.assertEqual(
                    execution.frozen(dict(zip(ascii_lowercase, row)))[0],
                    not any(execution.constraints(row)),
                )
        summary = saved("execution-seconds")["summary"]
        for name, (cost, elapsed, count, _) in summary.items():
            if count:
                self.assertLessEqual(cost + count * elapsed, count * summary["printed"][1])
        hits = Counter()
        for s in saved("primes"):
            for name, r in s["selected"].items():
                self.assertEqual(len(set(r["constants"])), 16)
                self.assertLessEqual(r["hits"], s["oracle"])
                hits[name] += r["hits"]
        self.assertEqual(hits, dict(frozen=384, single=397, pair=367, union=386, spectral=146))


class TransportTests(TestCase):
    def test_balanced(self):
        for d in (1, 2):
            # Three coordinate planes with zero triple intersection.
            cols = [[1 << j for j in range(64) if j >= 3 * d or j // d == i] for i in range(3)]
            for flags in product((0, 1), repeat=3):
                b = sum(x << (j * d) for j, x in enumerate(flags))
                result = transport.balanced(cols, b)
                possible = any(
                    tuple(map(bool, (x, y, x ^ y))) == flags
                    for x, y in product(range(1 << d), repeat=2)
                )
                self.assertEqual(result["feasible"], possible)

    def test_synthetic_and_original_fibres(self):
        archive = saved("transport")
        for key, d in archive.items():
            f = d["flat"]
            if not f:
                self.assertEqual(sum(not e["linear"] for e in d["mixed"]), 8)
                continue
            self.assertEqual(f["quotient"], f["ambient"])
            self.assertEqual(f["loops"], d["edges"] - d["vertices"] + 1)
            self.assertEqual(f["rank"], 2)
            minima = tuple(t.minimum_recipes(t.SHAPE, d["tensor"], 5))
            section = [evaluate(t.SHAPE, v) for v in f["terms"]]
            self.assertEqual(len(minima), len(section))
            self.assertEqual(max(map(len, f["terms"])), 2)
            coords = set()
            for i, (r, x) in enumerate(zip(minima, section)):
                sys = t.digit(
                    t.SHAPE, transport.representatives(t.SHAPE, r), t.bits(t.SHAPE, d["tensor"])
                )
                columns = list(map(t.pack, sys.columns))
                self.assertTrue(all(not t.pair(x, c) for c in columns))
                self.assertEqual(t.pair(x, d["reading"]), 1)
                self.assertEqual(len(basis(columns + f["projection"])), 64)
                coords.add(transport.dot(x, f["projection"]))
            self.assertEqual(len(coords), 1)
            self.assertTrue(all(not e["product"][2] for e in d["mixed"]))


def two_adic_pivots(rows, modulus):
    # Independent Gaussian elimination using only unit pivots modulo 2^k.
    m = [[v % modulus for v in row] for row in rows]
    count = 0
    while m:
        pos = next(((i, j) for i, row in enumerate(m) for j, x in enumerate(row) if x % 2), None)
        if pos is None:
            break
        i, j = pos
        pivot = m.pop(i)
        inv = pow(pivot[j], -1, modulus)
        for k, r in enumerate(m):
            if r[j]:
                m[k] = [(x - r[j] * inv * y) % modulus for x, y in zip(r, pivot)]
        count += 1
    counts = [count]
    if modulus > 2:
        counts.extend(two_adic_pivots([[x // 2 for x in row] for row in m], modulus // 2))
    return counts


class DigitTests(TestCase):
    def test_integer_routes(self):
        records = saved("digits")
        self.assertEqual(digits.smith([[2, 0], [0, 3]]), [1, 6])
        self.assertEqual(digits.smith([[0, 2, 4], [0, -4, -8]]), [2])
        for r in records["complexes"]:
            vectors = []
            for n, x, z, y, m in r["loops"]:
                self.assertEqual(m, n)
                vectors.append(
                    [a - b for a, b in zip(digits.route(n, x, z), digits.route(n, y, z))]
                )
            expected = [r["mod_two"], 0, int(n == 3085553)]
            self.assertEqual(two_adic_pivots(vectors, 8), expected)
            self.assertEqual(r["smith"], [1] * expected[0] + [4] * expected[2])
            self.assertEqual(len(vectors), r["rank"] + len(r["kernel"]))
            # Reconstruct the signed exponent matrix of the free basis.
            rows = []
            for w in r["pivots"] + r["kernel"]:
                c = Counter(w)
                rows.append([c[i] - c[-i] for i in range(1, len(vectors) + 1)])
            self.assertEqual(digits.smith(rows), [1] * len(rows))
            for k, level in r["levels"].items():
                self.assertEqual(level["rank"] + level["faces"], r["levels"]["6"]["rank"])
                self.assertLessEqual(level["control_rank"], level["rank"])
        work = records["work2"]
        self.assertEqual(work["levels"]["7"]["marked"], [13, 14])
        self.assertEqual(work["levels"]["8"]["combined"], 33)
        self.assertEqual(work["carry_kernel_at_eight"], 7)
        self.assertTrue(work["word"])
        self.assertEqual(len(work["projected_terms"]), 2)

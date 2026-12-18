"""Independent finite comparisons and archived Campaign IX certificates."""

import json
import subprocess
from collections import Counter
from itertools import combinations
from math import comb, isqrt
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.campaign9 import ARCHIVE
from composition.eight import matrix as previous
from composition.eight import transport as t
from composition.geometry import basis, evaluate, span, unfold
from composition.nine import execution, geometry, matrix, walsh
from composition.seven.forest import verify
from test_composition7 import kruskal
from test_composition8 import check


def saved(panel):
    return json.loads((ARCHIVE / (panel + ".json")).read_text())


class MatrixTests(TestCase):
    def test_pruning(self):
        driver = r"""
#define FANO_LIBRARY
#include "fano.cpp"
int main() {
    int r,n;
    while (std::cin>>r>>n) {
        if (r<8) {
            Table t;
            Span in;
            Stats st;
            for (int i=0;i<n;++i) {
                V v; std::cin>>v;
                V q=v>>r;
                if(q)t.insert(v,q); else in.add(v);
            }
            std::cout<<solve(t,in,r+3,st)<<"\n";
        } else {
            Cut c;
            c.cache.resize(1<<r);
            Basis b;
            std::vector<Matrix> piv;
            for(int i=0;i<r;++i) {
                U x; std::cin>>x;
                Matrix a=0;
                for(int j=0;j<5;++j)a|=outer(1<<j,(x>>(5*j))&31);
                c.companion[i]=a;
                b.add(1<<i);
                piv.push_back(a);
            }
            Counts stats;
            Work w;
            bool old=r==8?fits(piv,stats):!c.test(b,10);
            assert(old==!test(c,b,w));
            std::cout<<old<<"\n";
        }
    }
}
"""
        rng = Random(91)
        cases = []
        expected = []
        for r in range(1, 8):
            for i in range(36):
                pts = rng.sample(range(1, 1 << (r + 3 + i % 4)), r + 4 + i % 5)
                classes = sorted({x >> r for x in pts} - {0})

                def covers(keys):
                    allowed = set(span(keys))
                    trial = basis(x for x in pts if x >> r in allowed)
                    return len(trial) == len(basis([*trial, *(1 << j for j in range(r))]))

                expected.append(any(covers(z) for z in combinations(classes, min(3, len(classes)))))
                cases.append([r, len(pts), *pts])
        for r in (8, 9):
            for i in range(35):
                while True:
                    p = basis(rng.sample(range(1, 1 << (15 + i % 3 * 5)), r))
                    if len(p) == r:
                        break
                cases.append([r, r, *sorted(p, reverse=True)])
            cases.append([r, r, *[1 << i for i in reversed(range(r))]])
        data = "".join(" ".join(map(str, row)) + "\n" for row in cases)
        with TemporaryDirectory() as folder:
            exe = Path(folder) / "driver"
            subprocess.run(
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
                    exe,
                ],
                input=driver,
                text=True,
                check=True,
            )
            got = list(map(int, subprocess.check_output([exe], input=data, text=True).split()))
        self.assertEqual(len(got), len(cases))
        self.assertEqual(set(expected), {True, False})
        self.assertEqual(got[: len(expected)], expected)
        for i in (0, 36):
            self.assertEqual(set(got[len(expected) + i : len(expected) + i + 36]), {0, 1})

    def test_original_coordinates(self):
        name, h = next(previous.hosts())
        mask = saved("sample")[name]["masks"][0]
        atoms = tuple(previous.support(v) for i, v in enumerate(h) if mask >> i & 1)
        cuts = unfold(previous.SHAPE, evaluate(previous.SHAPE, atoms))
        tables = [previous.buckets(cuts, i) for i, c in enumerate(cuts) if len(basis(c)) == 7]
        table = min(tables, key=lambda w: len(w.get(0, [])))
        self.assertFalse(previous.fano(table, 7)[0])

    def test_census(self):
        census, sample = saved("matrix"), saved("sample")
        self.assertEqual(len(census), 10)
        total = Counter()
        for name, host in census.items():
            rows = host["strata"]
            self.assertEqual(sum(r["size"] for r in rows.values()), comb(23, 11))
            self.assertEqual(host["fano"], sample[name]["fano"])
            self.assertEqual(sum(host["fano"]["inside"].values()), rows["7"]["size"])
            for k, v in rows.items():
                self.assertEqual(v["checked"], sum(v["reasons"]))
                self.assertEqual(v["checked"], v["size"])
                self.assertEqual(v["reasons"][0], len(sample[name]["masks"]) if k == "7" else 0)
                total[k] += v["checked"]
        self.assertEqual(total, {"7": 5313, "8": 1662639, "9": 11852828})


class CompositionTests(TestCase):
    def test_sections(self):
        for rec in saved("transport").values():
            value = rec["tensor"]
            old = t.analyse(value)
            _, systems, adj = t.load_fibre(value)
            labels = old["vertices"]
            cols = [list(map(t.pack, systems[labels.index(i)].columns)) for i in range(3)]
            ranks = [{x for x, p in row} for row in rec["sets"]]
            self.assertFalse(ranks[0] & ranks[1])
            self.assertEqual(ranks[0] | ranks[1], ranks[2])
            for e in rec["edges"]:
                i, j = e["pair"]
                plan = e["fixed"]["example"]
                move = t.mapper(plan["source"], plan["destination"])
                self.assertEqual(len(t.basis(plan["destination"])), 16)
                self.assertEqual(len({move(x) for x in ranks[i]} & ranks[j]), e["fixed"]["size"])
                for x in t.kernel(cols[i] + cols[j]):
                    self.assertEqual(move(x), x)
            self.assertEqual(rec["old_sections_through_two"], 0)
            for key, limit in (("old_example", 3), ("adapted", 2)):
                row = rec[key]
                frames = row.get("frames", old["frames"])
                section = [evaluate(t.SHAPE, terms) for terms in row["terms"]]
                self.assertEqual(max(map(len, row["terms"])), limit)
                for f, x in zip(frames, section):
                    self.assertEqual(span(f)[row["coordinate"]], x)
                maps = {
                    (i, j): t.mapper(f, g)
                    for i, f in enumerate(frames)
                    for j, g in enumerate(frames)
                }
                for v, s in enumerate(systems):
                    i = labels[v]
                    self.assertEqual(t.pair(section[i], t.pack(s.rhs)), 1)
                    self.assertFalse(any(t.pair(section[i], t.pack(c)) for c in s.columns))
                    for u in adj[v]:
                        j = labels[u]
                        move = maps[i, j]
                        self.assertEqual(move(section[i]), section[j])
                        for x in t.kernel(cols[i] + cols[j]):
                            self.assertEqual(move(x), x)
                for loop in t.loops(adj):
                    for x in frames[labels[loop[0]]]:
                        y = x
                        for a, b in zip(loop, loop[1:]):
                            y = maps[labels[a], labels[b]](y)
                        self.assertEqual(x, y)

    def test_forest(self):
        rows = saved("compiler")
        self.assertEqual(len(rows), 13)
        for rec in rows.values():
            for kind in ("fixed", "one", "two"):
                self.assertEqual(verify([s[kind] for s in rec["stages"]]), rec[kind])
            self.assertEqual(rec["previous"], rec["fixed"])
            self.assertEqual(rec["one"], rec["two"])
            for stage in rec["stages"]:
                for k, i in (("one", 1), ("two", 2)):
                    self.assertEqual(min(t[i] for t in stage["trials"]), stage[k]["after"])
        self.assertEqual(sum(r["one"] < r["fixed"] for r in rows.values()), 12)

    def test_walsh(self):
        panels = saved("walsh")
        self.assertEqual(len(panels), 17)
        count = regions = 0
        with TemporaryDirectory() as folder:
            exe = matrix.build(folder, "cross")
            for rec in panels:
                roots = rec["roots"]
                setup, moves = walsh.describe(roots, rec["patch"])
                self.assertEqual(rec["setup"], setup)
                self.assertEqual(sum(rec["lower"].values()), 2048)
                check(self, rec["best"])
                if rec["best_live"]:
                    check(self, rec["best_live"])
                    self.assertEqual(rec["best_live"]["dead"], 0)
                self.assertEqual(
                    sum(v for k, v in rec["lower"].items() if int(k) <= 53), len(rec["proofs"])
                )
                for row in rec["regions"].values():
                    self.assertEqual(sum(row["costs"]), 32)
                    self.assertEqual(setup + 32, row["upper"])
                    regions += 1
                blocks = [tuple(int(z) ^ v for v in walsh.CODE) for z in rec["proofs"]]
                if not blocks:
                    continue
                raw = walsh.invoke(exe, roots, moves, blocks)
                # Compare one table row with a direct full-graph BFS.
                bfs = walsh.invoke(exe, roots, moves, queries=[(3, *([blocks[0][0]] * 16))])
                self.assertEqual(list(walsh.matrix(raw, 0)[1]), [bfs[x] for x in (0, *blocks[0])])
                for i, (ts, proof) in enumerate(zip(blocks, rec["proofs"].values())):
                    self.assertEqual(proof["method"], "tour")
                    m = walsh.matrix(raw, i)
                    points = list(dict.fromkeys([0, *[0 if x in roots else x for x in ts]]))
                    ids = {x: j for j, x in enumerate(ts, 1)}
                    ids[0] = 0

                    def distance(x, y):
                        return m[ids[x]][ids[y]]

                    (cert,) = proof["edges"]
                    cost = kruskal(distance, points, *cert["pair"], cert["potentials"])
                    self.assertEqual(cost, cert["eighths"])
                    self.assertGreater(cost, 16 * (53 - setup))
                    count += 1
        self.assertEqual((count, regions), (766, 40))

    def test_schedules(self):
        train, *holdout = saved("execution")
        self.assertEqual([x["n"] for x in holdout], [64] * 4)
        self.assertEqual(len({r for _, _, batch in execution.batches() for r in batch}), 448)
        for rec in holdout:
            self.assertLessEqual(rec["peak"], max(saved("calibration")["widths"]))
            self.assertEqual(rec["model"]["cost"], min(v["ns"] for v in rec["costs"].values()))
            for k, order in rec["orders"].items():
                if k.startswith("fixed_"):
                    self.assertEqual(order, train["orders"][k[6:]])
                self.assertEqual(sorted(order), list(range(14)))
        for planning, replay, total in saved("execution-seconds")["planning_replay_total"].values():
            self.assertAlmostEqual(planning + replay, total)
        totals = Counter()
        for rec in saved("primes"):
            for name, r in rec["selected"].items():
                self.assertEqual(len(set(r["constants"])), 16)
                self.assertLessEqual(r["hits"], rec["oracle"])
                totals[name] += r["hits"]
        self.assertEqual(totals, dict(frozen=383, single=403, pair=394, union=408, spectral=139))


class DigitTests(TestCase):
    def test_exact_support(self):
        rng = Random(92)
        for k in (1, 2, 3):
            f = [rng.randrange(2) for _ in range(64)]
            power = [0] * (1 << (6 // k))
            for s, x in zip(geometry.support_sets(6, k), geometry.walsh(f)):
                power[s] += x * x

            def digits(i):
                return [(i >> j) % (1 << k) for j in range(0, 6, k)]

            brute = [0] * len(power)
            for x, a in enumerate(f):
                for y, b in enumerate(f):
                    mask = sum(
                        1 << j for j, (u, v) in enumerate(zip(digits(x), digits(y))) if u != v
                    )
                    brute[mask] += a * b
            self.assertEqual(geometry.counts(power, k), [64 * v for v in brute])
        for r in saved("geometry")["suffix"]:
            self.assertEqual(
                geometry.counts(r["power"], r["base"].bit_length() - 1),
                [4096 * v for v in r["ordered_pairs"]],
            )

    def test_carries(self):
        # A carry out of i is a wrap of the low i+1 digits alone.
        rng = Random(93)
        for b in geometry.BASES:
            for _ in range(300):
                n, m = (rng.randrange(1, 10**7) for _ in range(2))
                mask = 0
                for i in range(25):
                    mod = b ** (i + 1)
                    if m >= n and n % mod + (m - n) % mod >= mod:
                        mask += 1 << i
                    if m < n and n % mod < (n - m) % mod:
                        mask -= 1 << i
                self.assertEqual(geometry.carries(n, m - n, b), mask)
        rows = saved("geometry")["full"]
        self.assertEqual(sum(r["squares"] for r in rows), 85704)
        self.assertEqual(sum(r["spectrum"].get("2", 0) for r in rows), 9303)
        for r in rows:
            self.assertEqual(sum(r["spectrum"].values()), r["squares"])
            for b, c in r["charts"].items():
                self.assertEqual(
                    sum(c.get(k, 0) for k in ("edge", "two", "longer", "length")), c["returns"]
                )
                if int(b) == r["base"]:
                    self.assertEqual(c["two"], c["returns"])
                    self.assertEqual(c["faces"], r["squares"])
                    self.assertFalse(c.get("unequal"))
                other = next(s for s in rows if s["centre"] == r["centre"] and s["base"] == int(b))
                for field in ("faces", "return_faces"):
                    self.assertEqual(c.get(field, 0), other["charts"][str(r["base"])].get(field, 0))
        # Reconstruct a full six-chart comparison from its centre alone.
        self.assertEqual(
            json.loads(json.dumps(geometry.chart(294001, 10, geometry.sieve(8192)))),
            next(r for r in rows if r["centre"] == 294001 and r["base"] == 10),
        )

    def test_isolation(self):
        report = saved("isolation")
        self.assertEqual(len(report["boundaries"]), 9)
        for k, certs in report["boundaries"].items():
            n = int(k)
            self.assertFalse(any(n % d == 0 for d in range(2, isqrt(n) + 1)))
            expected = {
                int(k[:i] + d + k[i + 1 :])
                for i in range(7)
                for d in "0123456789"
                if d != k[i] and (i or d != "0")
            }
            self.assertEqual(len(certs), 62)
            self.assertEqual(expected, {v for v, p in certs})
            for v, p in certs:
                self.assertTrue(1 < p < v and v % p == 0)
        self.assertEqual(len(report["policies"]), 28)
        for row in report["policies"]:
            self.assertEqual(row["total"], sum(row["costs"].values()))
            ids = {int(k) for k in report["boundaries"] if row["lo"] <= int(k) < 2 * row["lo"]}
            self.assertEqual(set(row["isolated"]), ids)
            if row["method"] == "natural":
                self.assertEqual(row["budgets"][0][2], len(ids))
                self.assertLessEqual(row["last"], 700 * row["n"])
            if row["method"] in ("signed", "power", "double", "diagonal"):
                self.assertGreater(row["setup"], 700 * row["n"])

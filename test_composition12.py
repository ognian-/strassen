"""Campaign XII. Reconstruct the controls and check the archived witnesses."""

import json
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.campaign12 import ARCHIVE
from composition.geometry import indices
from composition.twelve import (
    compiler,
    digits,
    execution,
    fox,
    matrix,
    reuse,
    transport,
    union,
    walsh,
)
from test_composition10 import cpp


def read(name, archive=ARCHIVE):
    return json.loads((archive / (name + ".json")).read_text())


class MatrixTests(TestCase):
    def test_strata(self):
        full = read("matrix")
        total = Counter()
        for k, r in read("strata").items():
            ranks = Counter()
            for code, count in r["ranks"].items():
                ranks[code[-1]] += count
            self.assertEqual(sum(ranks.values()), comb(23, 14))
            total.update(ranks)
            for key, n in ranks.items():
                self.assertEqual(n, sum(z[0] for z in full[k]["bins"][key].values()))
                masks = r["sample"][key]
                self.assertEqual(len(set(masks)), min(n, 256))
                self.assertTrue(all(m.bit_count() == 14 and m < 1 << 23 for m in masks))
        self.assertEqual(total, {"8": 26387, "9": 10597083})
        self.assertEqual(
            sum(v["bins"][r].get("-1", [0])[0] for v in full.values() for r in total), 6653135
        )

    def test_known_covers(self):
        driver = r"""
#define XII_LIBRARY
#include "../twelve/project.cpp"
#define FAST_LIBRARY
#include "../eleven/fast.cpp"
int main(){
  int n;
  while(std::cin>>n){
    Tensor t(n);
    Survey s;
    for(int i=0;i<n;++i)for(int j=0;j<3;j++)
      std::cin>>s.a[i][j],t[i][j]=s.a[i][j];
    Two f;
    int count=0;
    for(int i=0;i<3;i++){
      Cut &c=s.c[i];
      c.cache.assign(1<<n,0);
      for(int k=0;k<n;k++){
        c.companion[k]=outer(t[k][(i+1)%3],t[k][(i+2)%3]);
        for(int j=0;j<9;j++)c.slot[j]|=((t[k][i]>>j)&1)<<k;
      }
      s.b[i]=c.basis((1u<<n)-1);
      s.ranks[i]=s.b[i].rank;
    }
    for(int i=0;i<3;i++){
      Probe p(s.c[i],s.b[i]);
      if(!s.quotient(p,(1u<<n)-1,0,13)) return 1;
      for(int j=0;j<n;j++){
        auto u=project(t,i,t[j][i]);
        if(!f.run.screen(u,12))return 2;
        int k=(i+1)%3;
        if(!f.run.screen(project(u,k,t[(j+1)%n][k]),11))return 3;
      }
    }
    std::cout<<(n==4?f.test(t,count):0)<<" "<<s.ranks[0]<<" "<<count<<"\n";
  }
}
"""
        data = [[4, *[1 << i for i in range(4) for _ in range(3)]]]
        rng = Random(1202)
        for r in (8, 9):
            for _ in range(12):
                # An internal point on cut zero. The first r terms
                # generate all r directions on each leg.
                seq = [(1 << i,) * 3 for i in range(r)]
                seq.extend(
                    (
                        rng.randrange(1, 1 << (r - 1)) * 2,
                        rng.randrange(1, 1 << r),
                        rng.randrange(1, 1 << r),
                    )
                    for _ in range(13 - r)
                )
                data.append([13, *sum(seq, ())])
        rows = [list(map(int, line.split())) for line in cpp(driver, data)]
        self.assertEqual(rows[0], [0, 4, 12])
        self.assertEqual([r[1] for r in rows[1:]], [8] * 12 + [9] * 12)

    def test_sample(self):
        samples = read("sample")
        full = read("matrix")
        counts = {"8": Counter(), "9": Counter()}
        additional = 0
        with TemporaryDirectory() as d:
            exe = matrix.build(d, "project")
            for k, host in matrix.variants():
                for rank, masks in read("strata")[k]["sample"].items():
                    group = samples[k][rank]
                    self.assertEqual([v[0] for v in group], masks)
                    for m, inside, reason, first, second, *_ in group:
                        counts[rank][reason] += 1
                        self.assertGreater(first, 0)
                        self.assertEqual(second > 0, reason in (2, 4))
                        u = full[k]["picks"][str(m)]
                        if u >= 0:
                            additional += 1
                            self.assertEqual(u == 0, inside == 0)
                        if reason in (1, 2):
                            self.assertGreater(inside, 0)
                    ref = min(group, key=lambda v: sum(v[3:]))
                    line = check_output(
                        [exe], input=matrix.encode(host) + str(ref[0]) + "\n", text=True
                    )
                    self.assertEqual(list(map(int, line.split())), ref)
        self.assertEqual(counts["8"], {2: 2805, 4: 523})
        self.assertEqual(counts["9"], {1: 3194, 2: 2, 3: 132})
        self.assertEqual(additional, 4609)


class CircuitTests(TestCase):
    def test_walks(self):
        c = read("compiler")
        h = dict(compiler.x.variants())["smirnov-2"]
        first = list(compiler.x.flips(h))[c["first"]][1]
        hosts = {}
        for start, routes, winner, target in zip(
            (h, first), c["walks"], c["winners"], (69, 67), strict=True
        ):
            for (p, host), (path, i) in zip(compiler.walks(start), routes, strict=True):
                self.assertEqual(list(p), path)
                self.assertEqual(host, hosts.setdefault(i, host))
            self.assertEqual(min(c["results"][i]["price"] for p, i in routes), target)
            i = winner["index"]
            self.assertIn([winner["path"], i], routes)
            self.assertEqual(winner["host"], json.loads(json.dumps(hosts[i])))
            self.assertEqual(c["results"][i]["price"], target)
            self.assertEqual(c["results"][i]["forbidden"], target)
        self.assertEqual(len({compiler.key(h) for h in hosts.values()}), 128)
        f = compiler.x.f
        for i, host in hosts.items():
            r = c["results"][i]
            stages = [c["stages"][j]["program"] for j in r["stages"]]
            for p, rows in zip(stages, zip(*host), strict=True):
                circuit = f.Circuit(0, p["gates"], p["outputs"])
                f.trace(circuit, rows)
                f.trace(circuit.transpose(9), tuple(zip(*rows)))
            self.assertEqual(f.verify(stages), r["price"])
            self.assertEqual(r["fixed"], r["price"])
            self.assertEqual(r["refit"], r["price"])

    def test_mixed_walsh(self):
        report = read("walsh")
        lib = walsh.library()
        self.assertEqual(min(map(int, report["individual"])), 28)
        self.assertEqual(report["frontier"], comb(314, 2) + 313 * 219)
        for k, r in report["circuits"].items():
            q = walsh.compose(lib, r["plans"], r["raw"])
            self.assertEqual(json.loads(json.dumps(q)), r)
            self.assertEqual(
                q["price"],
                57 if k in ("distinct_live_suffix", "different_raw", "different_boundary") else 56,
            )
            left, right = [set(walsh.interface(lib[i], c)) for i, e, c in r["plans"]]
            if k == "different_boundary":
                self.assertNotEqual(left, right)
            if k == "distinct_live_suffix":
                a, b = [
                    {v for j, (_, v) in enumerate(lib[i].wire) if not (e >> j & 1)}
                    for i, e, c in r["plans"]
                ]
                self.assertNotEqual(a, b)
            if k == "different_raw":
                a, b = [
                    {lib[i].wire[8 + j][1] for j in indices(mask)}
                    for i, mask in zip(r["raw"], r["required"])
                ]
                self.assertNotEqual(a, b)

    def test_incidence(self):
        r = read("reuse")
        for v in r["tasks"].values():
            w = v["cones"]
            p = reuse.incidence(w)
            self.assertEqual(sum(p.values()), v["full"][-1])
            queries = [0, 1, (1 << len(w)) - 1, 2, 7, 5, 0]
            direct = [reuse.direct(w, m) for m in queries]
            self.assertEqual(direct, list(reuse.incremental(w, queries)))
            self.assertEqual(direct, [reuse.totals(p, m, len(w))[-1] for m in queries])
        c = read("compiler")
        w = [reuse.matrix(c, s) for s in c["results"]]
        for m, (best, price, methods) in enumerate(r["choices"], 1):
            self.assertEqual((price, best), min((reuse.direct(z, m), i) for i, z in enumerate(w)))
            for i, _, cost in methods:
                self.assertEqual(reuse.direct(w[i], m), cost)
        self.assertEqual(
            [sum(v[j][2] > t for _, t, v in r["choices"]) for j in range(3)], [225, 350, 43]
        )

    def test_selection(self):
        a = read("execution")
        for v in a:
            self.assertEqual(v["accepted"], execution.accept(*v["validation"]))
            self.assertEqual(v["nodes"][2], v["nodes"][int(v["accepted"])])
        self.assertEqual(sum(v["accepted"] for v in a), 24)
        self.assertEqual(sum(v["positives"] for v in a), 0)
        w = read("reuse")["tasks"]["execution"]["cones"]
        self.assertEqual(reuse.transfer(w, a), [r["nodes"][:2] for r in a])
        s = read("primes")
        self.assertEqual([(r["degree"], r["start"]) for r in s], list(product((4, 5), (464, 496))))
        self.assertEqual(sum(r["selected"]["single"]["hits"] for r in s), 394)


class TransportTests(TestCase):
    def test_conflicts(self):
        r = read("transport")
        cycles = Counter()
        for key, source in read("transport", transport.TEN).items():
            v = r[key]
            cols, spaces, overlap = transport.data(source)
            if not source["flat"]:
                best = v["best"]
                self.assertEqual((v["loss"], v["bound"], best["loss"]), (9, 8, 8))
                q = transport.unequal(spaces, overlap, source["reading"], best["seed"])
                self.assertEqual(q["projection"], best["projection"])
                replay = transport.retract(spaces, overlap, q)
                self.assertEqual(replay["frames"], best["frames"])
                self.assertEqual(sum(best["losses"]), 8)
                continue
            opts = v["options"]
            for choices, c in zip(opts, cols, strict=True):
                for a in choices:
                    self.assertFalse(transport.dot(a, c))
                    self.assertTrue(transport.t.pair(a, source["reading"]))
            for case in v["cores"]:
                edges = case["edges"]
                self.assertIsNone(transport.assignment(opts, edges))
                for i, solution in enumerate(case["deletions"]):
                    for j, a in enumerate(solution):
                        self.assertIn(a, opts[j])
                    for u, w in edges[:i] + edges[i + 1 :]:
                        a, b = solution[u], solution[w]
                        self.assertTrue(a == b or (a not in opts[w] and b not in opts[u]))
                        if case["cycle"]:
                            ids = case["vertices"]
                            frames = case["frames"][i]
                            x, y = frames[ids.index(u)], frames[ids.index(w)]
                            self.assertEqual((x[0], y[0]), (a, b))
                            f = transport.t.mapper(x, y)
                            self.assertTrue(all(f(t) == t for t in overlap[u, w]))
                if case["cycle"]:
                    cycles[len(edges)] += 1
        self.assertEqual(cycles, {6: 11, 8: 1})
        self.assertEqual((r["triangle"]["trees"], r["triangle"]["good"]), (3, 3))
        self.assertEqual([r[k]["good"] for k in ("107", "364")], [6626, 6780])


class ArithmeticTests(TestCase):
    def test_lift_enumeration(self):
        # Exhaust congruence solutions before projecting onto parity.
        rng = Random(1203)
        for _ in range(18):
            a, b = [
                [tuple(rng.randrange(-4, 5) for _ in range(3)) for _ in range(rng.randrange(1, 4))]
                for j in range(2)
            ]
            state = union.reduce_flags(a, depth=4)
            levels = union.flags(union.reduce_flags(b, state, depth=4))
            for j, dual in enumerate(levels, 1):
                m = 1 << j
                truth = {
                    union.parity(w)
                    for w in product(range(m), repeat=3)
                    if all(sum(x * y for x, y in zip(w, v)) % m == 0 for v in a + b)
                }
                self.assertEqual(
                    truth, {h for h in range(8) if all((h & v).bit_count() % 2 == 0 for v in dual)}
                )
                for h in truth:
                    self.assertEqual(union.parity(union.lift(a + b, h, j)), h)

    def test_four_way(self):
        v = read("union")["four_way"]
        loops = next(c["loops"] for c in union.charts() if c["centre"] == v["centre"])
        rows = {b: union.observe(loops, b) for b in v["labels"]}
        self.duals(union.select(rows, v["labels"]), [v["dual"]])
        for b, w in v["omitted"].items():
            self.assertEqual(union.parity(w), v["dual"]["direction"])
            for j, matrix0 in rows.items():
                residuals = [sum(a * x for a, x in zip(row, w, strict=True)) for row in matrix0]
                if j == int(b):
                    self.assertTrue(any(x % 4 for x in residuals))
                else:
                    self.assertFalse(any(x % 8 for x in residuals))
        groups = [g for q in read("rdic").values() for g in q["configurations"]]
        self.assertEqual(Counter(g["order"] for g in groups), {0: 44, 1: 4, 3: 26})
        self.assertEqual(
            Counter(m.bit_count() for g in groups for m in g["minimal"]), {2: 55, 3: 43, 4: 14}
        )
        for g in groups:
            self.assertEqual(g["order"], sum(x == "1" for x in g["factors"].values()))

    def test_factorization(self):
        r = read("union")
        self.assertEqual(r["bits"], [2, 4, 8, 10, 12, 16])
        flags = r["levels"]["3085553"][-1]
        for m, (a, b) in enumerate(zip(flags["intersections"], flags["common"])):
            gap = (1 << (22 if m & 16 else 26)) if (m & 9) == 9 else 0
            self.assertEqual(a - b, gap)
        self.assertEqual([m for m, x in enumerate(flags["overcount"]) if x], [9, 25])
        for a, b in product(range(1, 5), repeat=2):
            t = Q(a, b)
            self.assertEqual(
                sum(c * t**j for j, c in enumerate(flags["diagonal"])),
                (1 << 26) * t**2 * (1 - t) ** 3 * (1 - t / 16),
            )
        self.assertEqual(r["matching"]["pair"]["counts"]["union"], 3)
        for row in r["levels"]["1282529"]:
            self.assertEqual(row["union"][22] - row["union"][14], 1 << 20)
        a, b = r["controls"]
        self.assertEqual(a["intersections"], b["intersections"])
        self.assertEqual((a["common"][-1], b["common"][-1]), (1, 2))

    def test_updates(self):
        r = read("rdic")
        self.assertEqual(sum(a["jobs"] for a in r.values()), 7560)
        self.assertEqual(sum(len(a["witnesses"]) for a in r.values()), 446)
        for entry in union.charts():
            g = r[str(entry["centre"])]
            for case in g["witnesses"]:
                rows = [
                    v
                    for b in (*case["first"], case["extra"])
                    for v in union.observe(entry["loops"], b)
                ]
                self.duals(rows, case["certificates"])
        self.assertEqual(
            Counter((a, b) for _, _, a, b in r["3085553"]["prediction"]),
            {(True, 1): 100, (False, 0): 189, (False, 1): 36},
        )

    def duals(self, rows, witnesses):
        for w in witnesses:
            v = [sum(x * y for x, y in zip(w["dual"], c, strict=True)) for c in zip(*rows)]
            divisor = 1 << (w["k"] - 1)
            self.assertTrue(all(x % divisor == 0 for x in v))
            self.assertEqual(union.parity([x // divisor for x in v]), w["functional"])
            self.assertEqual((w["functional"] & w["direction"]).bit_count() % 2, 1)

    def test_deletions(self):
        r = read("digits")
        a = r["3085553"]
        minimal = []
        for i, (_, _, v) in enumerate(a["single"]):
            if 4 not in v:
                minimal.append([i])
        for (i, j), (_, _, v) in zip(combinations(range(86), 2), a["pairs"], strict=True):
            if not any(d % 4 == 0 for d in v) and [i] not in minimal and [j] not in minimal:
                minimal.append([i, j])
        self.assertEqual(a["minimal"], minimal)
        self.assertEqual(Counter(map(len, minimal)), {1: 14, 2: 8})
        records = {}
        for g in read("refine"):
            n = g["centre"]
            loops = digits.rebase(n, r[str(n)]["components"], g["pairs"][0])
            rows = [v for b in union.BASES for v in union.observe(loops, b)]
            self.assertEqual(union.smith(rows), g["invariants"])
            self.assertEqual(
                g["rank235"], [sum(v % p != 0 for v in g["invariants"]) for p in (2, 3, 5)]
            )
            self.duals(rows, g["certificates"])
            for pair in g["pairs"]:
                records[tuple(pair)] = g
        self.assertEqual(len(records), 26)
        a, b = records[14, 76], records[14, 78]
        self.assertEqual(a["profile"][:3], b["profile"][:3])
        self.assertEqual(a["dimensions"][:3], b["dimensions"][:3])
        self.assertEqual((a["dimensions"][3], b["dimensions"][3]), (21, 20))
        self.assertEqual(records[49, 53]["rank235"], [18, 17, 18])

    def test_clock(self):
        a = read("fox")
        self.assertEqual(a["partial"]["ranks"][:3], [6, 9, 10])
        self.assertEqual(a["partial"]["observations"], [60136, 60366, 60366])
        r = a["mixture"]
        self.assertEqual(fox.recover(range(2, 9), r["moments"]), r["coefficients"])
        self.assertEqual(r["moments"][:4], [0, 0, 0, -377487360])
        self.assertEqual(r["samples"][1], ["1/2", "2031616", "507904"])
        self.assertEqual(fox.recover([1, 4, 9], [3, 12, 78]), [Q(5, 4), Q(1), Q(3, 4)])
        self.assertEqual(json.loads(json.dumps(fox.mixture(ARCHIVE))), r)

    def test_storage(self):
        r = read("fox")["jets"]
        v = r["plans"]
        self.assertEqual((v["202"]["work"], v["202"]["peak_slots"]), (5663, 202))
        self.assertEqual((v["256"]["work"], v["256"]["peak_slots"]), (3927, 232))
        self.assertEqual(json.loads(json.dumps(fox.jets({}))), r)

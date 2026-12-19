"""Replay Campaign XIV witnesses without repeating the full host and matrix sweeps."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb, log2, sqrt
from random import Random
from unittest import TestCase

from composition.campaign14 import ARCHIVE
from composition.fourteen import (
    compiler,
    execution,
    figure,
    fox,
    matrix,
    rates,
    rdic,
    transport,
    walsh,
    wires,
)
from composition.geometry import basis, indices
from test_composition10 import cpp


def read(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


class Programs(TestCase):
    def test_prices(self):
        s = read("search")
        self.assertEqual(
            (len(s["routes"]), min(s["prices"]), s["prices"].count(66)), (1579, 66, 41)
        )
        self.assertEqual(compiler.x.a.x.f.verify(s["programs"]), 66)
        c = read("compiler")
        self.assertEqual(
            [j for j, x in enumerate(c["certificates"]) if not x["strict"]],
            [4, 24, 26, 28, 29, 30, 32, 33],
        )
        self.assertEqual(c["ids"]["111"], 4)
        for cert, emb in zip(c["certificates"], c["embedding"], strict=True):
            covered = set()
            target = c["support"].copy()
            for i, new in emb["growth"]:
                self.assertEqual(new & target[i], target[i])
                target[i] = new
            for m, ref in enumerate(c["baseline"], 1):
                hit = [d for on, off, d in cert["cubes"] if on & m == on and not off & m]
                self.assertLessEqual(len(hit), 1)
                p, a, b, z = hit[0] if hit else (0, 0, 0, 0)
                if hit:
                    covered.add(m)
                self.assertEqual(ref[0] + p, sum(bool(k & m) for k in target))
                self.assertTrue(a >= p >= 0 and z >= p and b == 0)
            self.assertEqual(len(covered), cert["strict"])
        for m, (v, lines) in enumerate(zip(c["baseline"], c["frontiers"], strict=True), 1):
            for cost in map(Fraction, [0, 1, 12, 16, 32, 64, 1000]):
                optimum = min(compiler.price(v, cost), m.bit_count() * (2 + 3 * cost))
                self.assertEqual(
                    {
                        a * cost + b
                        for a, b, lo, hi, _ in lines
                        if Fraction(lo) <= cost and (hi is None or cost <= Fraction(hi))
                    },
                    {optimum},
                )

    def test_transport(self):
        v = read("transport")
        self.assertEqual(len(v["mapping"]), 46)
        self.assertEqual(
            sorted(len(v["certificates"][str(m)]["vertices"]) for m in v["cores"]), [6] * 4 + [8]
        )
        for k, r in v["mapping"].items():
            self.assertEqual(r, [m for m in v["cores"] if int(k) & m == m])
        for m in v["cores"]:
            self.assertGreater(v["certificates"][str(m)]["collapses"], 0)
            for i in indices(m):
                self.assertIn("frames", v["certificates"][str(m ^ (1 << i))])
        self.assertEqual(json.loads(json.dumps(transport.obstruction())), v["finite"])

    def test_walsh(self):
        w = read("walsh")
        self.assertEqual(w["boundaries"], 350457)
        self.assertGreaterEqual(w["examples"]["multiple"]["live"], 2)
        for v in w["examples"].values():
            for tag in ("circuit", "single"):
                h = v[tag]
                p = walsh.x.Program(16)
                p.ops = list(map(tuple, h["ops"]))
                p.outputs = h["outputs"]
                p.check()
                self.assertEqual(len(p.ops), 72)

    def test_batches(self):
        e = read("execution")
        self.assertEqual(min(e["training"], key=e["training"].get), "12")
        for r in e["streams"]:
            for key, price in r["prices"].items():
                self.assertEqual(
                    execution.replay(r["batches"], int(key), 0, r["training"])[0], price
                )
        self.assertEqual(sum(r["prices"]["12"] for r in e["streams"]), 439442)
        self.assertEqual(
            [r["selected"]["frozen"]["hits"] for r in read("primes")], [108, 96, 96, 103]
        )


class Projections(TestCase):
    def test_catalogues(self):
        # Directly enumerate every span of at most three productive labels.
        # Include a line plus a disjoint rank-two gain and a cap of size four.
        driver = r"""
#define XIV_MATRIX_LIBRARY
#include "../fourteen/matrix.cpp"
int main(){
 int n,u;
 while(std::cin>>n>>u){
    Basis inside;
    if(u)inside.add(1);
    std::map<Matrix,Family> f;
    for(int j=0;j<n;j++){
       unsigned key,a,b;
       std::cin>>key>>a>>b;
       auto v=inside;v.add(a);v.add(b);
       f.emplace(key,Family{0,v});
    }
    std::cout<<joint(f,inside)<<"\n";
 }
}
"""
        rng = Random(1414)
        rows = []
        expected = []

        def fixture(inside, f):
            if len(basis([inside] + [x for h in f.values() for x in h])) < 5:
                return

            def enough(triple):
                a, b, c = triple
                plane = {a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c}
                return len(basis([inside] + [x for k in plane for x in f.get(k, ())])) >= 5

            ok = any(enough(t) for t in combinations([0, *f], 3)) if len(f) > 1 else True
            rows.append([len(f), inside])
            rows.extend([k, *r] for k, r in f.items())
            expected.append(int(ok))

        for fourth in (3, 7, 8):
            f = {1: (1, 0), 2: (2, 0), fourth: (4, 0), 4: (8, 16)}
            fixture(0, f)
        for _ in range(1600):
            u = rng.randrange(2)
            f = {
                k: (rng.randrange(2, 64), rng.randrange(2, 64) if rng.random() < 0.12 else 0)
                for k in rng.sample(range(1, 32), rng.randrange(5, 14))
            }
            fixture(u, f)
        self.assertEqual(expected[:3], [1, 1, 0])
        self.assertEqual(list(map(int, cpp(driver, rows))), expected)

    def test_windows(self):
        ref = matrix.residual()
        v = read("matrix")
        for k, masks in ref.items():
            r = v[k]
            self.assertEqual(r["stats"][0], len(masks))
            self.assertEqual(len(set(masks) - set(r["excluded"])), r["left"])
            self.assertEqual(len(r["excluded"]) + r["left"], len(masks))
        prior = json.loads((matrix.ARCHIVE / "coverage.json").read_text())["totals"]
        survivors = sum(r["left"] for r in v.values())
        newly_excluded = sum(len(r["excluded"]) for r in v.values())
        self.assertEqual((survivors, newly_excluded), (349042, 12952))
        self.assertEqual(survivors + prior["open8"], 372060)
        self.assertEqual(prior["excluded"] + newly_excluded, 10251410)
        self.assertEqual(
            survivors + prior["open8"] + prior["excluded"] + newly_excluded, len(v) * comb(23, 14)
        )


class Arithmetic(TestCase):
    def test_routes(self):
        d = read("digits")
        self.assertEqual([sum(not row[3] for row in r["checks"]) for r in d], [27, 26])
        for r in d:
            for _, f, h, _, a, b in r["checks"]:
                self.assertEqual(((f & h).bit_count() % 2, a, b), (1, 10, 14))

    def test_learning(self):
        charts = {c["centre"]: c["loops"] for c in rdic.u.charts()}
        stats = Counter()
        for r in read("rdic"):
            obs = {}
            for c in r["trained"]:
                for b, _ in c["rows"]:
                    self.assertNotIn(b, rdic.HOLD)
                    if b not in obs:
                        obs[b] = rdic.u.observe(charts[r["centre"]], b)
                q = 2 ** (c["arrival"] - 1)
                v = [
                    sum(x * y for x, y in zip(c["dual"], col, strict=True))
                    for col in zip(*(obs[b][j] for b, j in c["rows"]))
                ]
                self.assertTrue(all(x % q == 0 for x in v))
                self.assertEqual(rdic.u.parity(x // q for x in v), c["functional"])
            for m, b, drop, gap, i, j in r["cases"]:
                self.assertIn(b, rdic.HOLD)
                self.assertTrue((i is None or j is not None) and (j is None or gap > 0))
                stats.update(
                    dict(
                        total=1,
                        truth=gap > 0,
                        old=i is not None and i < r["initial"],
                        fit=i is not None,
                        transfer=j is not None,
                    )
                )
        self.assertEqual(stats, dict(total=33312, truth=4847, old=1544, fit=3884, transfer=4008))

    def test_restrictions(self):
        panel = read("union")
        for r in panel:
            t = dict(r["terms"])
            gaps = [
                (-1) ** m.bit_count()
                * t.get(m & ~r["neutral"], 0)
                * (-1) ** (m & r["neutral"]).bit_count()
                for m in range(128)
            ]
            self.assertGreaterEqual(min(gaps), 0)
            self.assertEqual(json.loads(json.dumps(rdic.restricted(gaps)))["terms"], r["terms"])
            self.assertEqual(rdic.restricted(gaps)["full"], r["full"])
        self.assertEqual(sum(bool(r["nonzero"]) and not r["full"] for r in panel), 20)
        self.assertEqual(max(r["alphabet"] for r in panel), 6)

    def test_five_modes(self):
        p = read("fox")
        self.assertEqual(p["ranks"][:4], [7, 11, 14, 15])
        self.assertEqual(fox.kernel(p["rows"][:14]), p["two"])
        h = [fox.hessian(p["types"], v) for v in p["two"]]
        self.assertEqual(fox.minors(h[:3]), p["minors"])
        self.assertEqual(fox.rank(p["minors"]), 10)
        self.assertEqual(p["bounded"]["collisions"], 0)
        self.assertEqual(p["clocks"]["130"][0], p["clocks"]["138"][0])
        self.assertNotEqual(p["clocks"]["130"][1], p["clocks"]["138"][1])

    def test_bipartitions(self):
        p = read("wires")
        self.assertEqual(p["bipartitions"], comb(36, 18) // 2)
        self.assertEqual(wires.exceptions(), p["exceptional"])
        self.assertEqual(len(set(p["exceptional"])), 30)
        self.assertEqual([v["packet"][1] for v in p["balanced"]], [122, 130, 134, 136, 138])
        self.assertEqual(p["unbalanced"], [2, 25, 9])
        self.assertEqual(sum(r["shapes"] for r in p["balanced"]), 58)

    def test_schedules(self):
        self.assertEqual(wires.records({}, ARCHIVE), read("records"))
        self.assertEqual([r["s"] for r in read("records")], [36, 2, 1, 1296, 26, 2, 2, 1])

    def test_curves(self):
        chart = read("rates")
        self.assertEqual(figure.render(chart) + "\n", (ARCHIVE / "rates.svg").read_text())
        p = chart["full"]
        for a, s, t, f, u, _ in p["curve"]:
            self.assertGreaterEqual(s + 1e-10, f)
            if Fraction(a) >= Fraction(5, 6):
                self.assertAlmostEqual(f, 0)
            if Fraction(a) >= Fraction(5, 4):
                self.assertAlmostEqual(s, 0)
        self.assertAlmostEqual(rates.rate([1, 25, 10], [36], 1)[0], log2(36 / (25 + 2 * sqrt(10))))
        for r in p["finite"]:
            self.assertEqual(r["values"][r["n"]]["fused"], 2)
        self.assertEqual(p["finite"][-1]["values"][240]["separate"], 3804517893494556)

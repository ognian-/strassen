"""Independent controls and replay for Campaign XVII."""

import json
from collections import Counter
from itertools import product, permutations
from math import comb, gcd, isqrt
from fractions import Fraction
from random import Random
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.campaign17 import ARCHIVE
from composition.campaign16 import ARCHIVE as XVI
from composition.seventeen import (
    compiler,
    matrix,
    digits,
    wires,
    trees,
    fox,
    schedules,
    rdic,
    walsh,
)
from composition.geometry import basis
from composition.seventeen import comparisons
from composition.fifteen.wires import modular_rank, points
from test_composition10 import cpp


def read(name, archive=ARCHIVE):
    return json.loads((archive / (name + ".json")).read_text())


class Projections(TestCase):
    def test_extensions(self):
        # Exhaustive ten-dimensional reference without either of the rank screens.
        driver = r"""
#define XVII_LIBRARY
#include "../seventeen/matrix.cpp"
int main(){
 unsigned long long m;
 while(std::cin>>m){
  std::vector<Matrix> w={m},piv;
  for(int j=1;j<9;j++){std::cin>>m;w.push_back(m);}
  Matrix span[512]={};
  Basis inside,low;
  for(int j=0;j<9;j++){
   piv.push_back(reduce(w[j],piv));
   std::sort(piv.rbegin(),piv.rend());
   for(int i=0;i<1<<j;i++){
    int k=i+(1<<j);
    span[k]=span[i]^w[j];
    if(one(span[k]))inside.add(k);
    if(mrank(span[k])<=2)low.add(k);
   }
  }
  std::map<Matrix,Family> f;
  Rows two,three;
  for(U i=1;i<512;i++)if(outside(inside,i)){
   if(mrank(span[i])==2){
    catalogue(span[i],i,piv,f,inside);
    two.push_back({i,span[i]});
   }else if(mrank(span[i])==3)three.push_back({i,span[i]});
  }
  bool ok=inside.rank>=5||decide(piv,inside,f,two,three,low);
  bool truth=inside.rank>=5;
  for(auto &[key,g]:f){
   auto p=piv;
   p.push_back(key);
   std::sort(p.rbegin(),p.rend());
   Counts stats;
   if(fits(p,stats)){truth=true;break;}
  }
  std::cout<<ok<<" "<<truth<<" "<<inside.rank<<" "<<f.size()<<"\n";
 }
}
"""
        rng = Random(1703)
        rows = []
        good = []
        for i in range(160):
            pts = []
            for j in range(12):
                a, b = rng.randrange(1, 128), rng.randrange(1, 128)
                pts.append(sum(b << (9 * k) for k in range(7) if a >> k & 1))
            if len(basis(pts)) != 12:
                continue
            u = pts[3:]
            labels = (
                [1, 1, 1, 1, 2, 2, 2, 2, 3],
                [0, 0, 0, 1, 1, 2, 3, 5, 7],
                [0, 0, 0, 0, 1, 1, 2, 2, 7],
                [1, 1, 2, 2, 3, 3, 5, 6, 7],
            )[i % 4]
            for j, t in enumerate(labels):
                for k in range(3):
                    if t >> k & 1:
                        u[j] ^= pts[k]
            if i % 8 >= 4:
                u[-1] = sum(rng.randrange(128) << (9 * k) for k in range(7))
            if len(basis(u)) == 9:
                rows.append(u)
                good.append(i % 8 < 4)
        counts = Counter()
        for row, planted in zip(cpp(driver, rows), good, strict=True):
            actual, exact, inside, n = map(int, row.split())
            self.assertEqual(actual, exact)
            if planted:
                self.assertTrue(exact)
            if inside < 5:
                counts["internal"] += inside >= 3
                counts["wide"] += n > 21
                counts[exact] += 1
        for k in ["internal", "wide", 0, 1]:
            self.assertGreater(counts[k], 5, counts)

    def test_all_directions(self):
        # Recompute every projected rank on small full support examples.
        driver = r"""
#define XVII_LIBRARY
#include "../seventeen/matrix.cpp"
bool reference(Cut &c, int dim){
  Basis pass;
  for(U v=1; v<(1u<<dim); v++){
    std::vector<Matrix> p;
    for(int j=0; j<9; j++){
      auto x=c.companion[j];
      x^=outer(v,(x>>(9*__builtin_ctz(v)))&511);
      x=reduce(x,p);
      if(!x)break;
      p.push_back(x);
      std::sort(p.rbegin(),p.rend());
    }
    if(p.size()<9){pass.add(v);continue;}
    Matrix w[512]={};
    Basis inside;
    for(int j=0;j<9;j++)
      for(int i=0;i<1<<j;i++){
        int k=i+(1<<j);
        w[k]=w[i]^p[j];
        if(one(w[k]))inside.add(k);
      }
    if(inside.rank>=5){pass.add(v);continue;}
    std::map<Matrix,Family> f;
    for(int i=1;i<512;i++)if(mrank(w[i])==2&&outside(inside,i))
      catalogue(w[i],i,p,f,inside);
    for(auto &[key,g]:f){
      auto ext=p;
      ext.push_back(key);
      std::sort(ext.rbegin(),ext.rend());
      Counts stats;
      if(fits(ext,stats)){pass.add(v);break;}
    }
  }
  return pass.rank==dim;
}
int main(){
  int dim;
  while(std::cin>>dim){
    Cut c;
    c.cache.resize(512);
    Basis coords;
    for(int i=0;i<9;i++){
      uint64_t x;
      std::cin>>x;
      c.companion[i]=x;
      coords.add(1u<<i);
    }
    Probe q(c,coords);
    bool a=scan17(q,false,dim);
    bool b=reference(c,dim);
    std::cout<<a<<" "<<b<<"\n";
  }
}
"""
        rng = Random(1704)
        fixtures = []
        flags = []
        for i in range(10):
            dim = 6
            while True:
                left = [rng.randrange(1, 1 << dim) for _ in range(13)]
                points = [
                    sum(b << (9 * j) for j in range(dim) if a >> j & 1)
                    for a in left
                    for b in [rng.randrange(1, 128)]
                ]
                w = points[4:]
                for j in range(9):
                    for z in range(4):
                        if rng.randrange(2):
                            w[j] ^= points[z]
                if i % 2:
                    w[-1] = sum(rng.randrange(128) << (9 * j) for j in range(dim))
                columns = [
                    sum(((x >> (9 * j + k)) & 1) << j for j in range(dim))
                    for x in w
                    for k in range(7)
                ]
                if len(basis(w)) == 9 and len(basis(columns)) == dim:
                    break
            fixtures.append([dim, *w])
            flags.append(i % 2 == 0)
        seen = set()
        for row, planted in zip(cpp(driver, fixtures), flags, strict=True):
            actual, exact = map(int, row.split())
            self.assertEqual(actual, exact)
            if planted:
                self.assertTrue(exact)
            seen.add(exact)
        self.assertEqual(seen, {0, 1})

    def test_population(self):
        before = matrix.residual()
        now = read("matrix")
        self.assertEqual(sum(map(len, before.values())), 200868)
        for k, v in now.items():
            total, _, _, _, _, queries, low, hits, _, _, _, deficit, fallback = v["stats"]
            self.assertEqual(total, len(before[k]))
            self.assertEqual(len(set(before[k]) - set(v["excluded"])), v["left"])
            self.assertEqual(v["left"] + len(v["excluded"]), total)
            self.assertEqual(queries, low + deficit + hits + fallback)
        self.assertEqual(sum(r["left"] for r in now.values()), 1164)
        self.assertEqual(sum(len(r["excluded"]) for r in now.values()), 199704)
        jobs = []
        for k, masks in before.items():
            kept = sorted(set(masks) - set(now[k]["excluded"]))
            jobs.append((k, [*masks[:3], masks[-1], kept[len(kept) // 2], now[k]["excluded"][0]]))
        lines = matrix.survey("matrix", jobs, {}, 3, Path(matrix.__file__).parent)
        for k, masks in jobs:
            self.assertEqual({int(w) for w in lines[k][:-1]}, set(masks) & set(now[k]["excluded"]))

    def test_sections(self):
        data = read("transport")
        for k, frames, collapsed in [("107", 11638, 96), ("364", 14301, 512)]:
            a = data[k]["graphs"]
            self.assertEqual(len(a), 2289)
            self.assertEqual(len({(tuple(v), e) for v, e, _ in a}), len(a))
            self.assertEqual(sum(len(v) == 9 for v, _, _ in a), comb(18, 2))
            counts = Counter((s[0] > 0) - (s[0] < 0) for v, e, items in a for s in items)
            self.assertEqual(counts, {1: frames, 0: collapsed})


class Directions(TestCase):
    def test_compression(self):
        # Toy filtration on three dependent letters and two coloops.
        # Move one coloop onto a regular letter in every two-copy fibre.
        v = [[1] * 5, [0, 1, 2, 0, 0], [0, 0, 0, 1, 0], [0, 0, 0, 0, 1], [0, 0, 1, 0, 0]]
        weights = [0, 1, 1, 1, 2]
        rng = Random(1700)
        for _ in range(120):
            S = {(x, y) for x, y in product(range(5), repeat=2) if rng.randrange(3) == 0}
            T = {(1 if x == 3 and (1, y) not in S else x, y) for x, y in S}
            self.assertEqual(len(S), len(T))
            for b in (1, 2, 3):

                def rank(A):
                    return modular_rank(
                        [
                            [v[i][x] * v[j][y] for x, y in A]
                            for i, j in product(range(5), repeat=2)
                            if weights[i] + weights[j] <= b
                        ],
                        7,
                    )

                self.assertLessEqual(rank(T), rank(S))

    def test_price(self):
        a = read("wires")
        self.assertEqual(a["checks"], 76860)
        seed = a["mixed"][2]
        groups = []
        for h in seed["grids"]:
            c = points(h)
            groups.append([c, sorted(set(product(range(1, 7), repeat=2)) - set(c))])
        self.assertEqual(wires.price([groups[0]] * 7, 7), 3)
        self.assertEqual(wires.price(groups * 7, 12), 68)
        self.assertEqual(
            wires.price([[[(i, j)] for i, j in product(range(1, 7), repeat=2)]] * 2, 0), 1
        )
        self.assertEqual(wires.price([[list(product(range(1, 7), repeat=2))]] * 10, 10), 11)
        with self.assertRaises(ValueError):
            wires.price([[[[1, 2]]]], 0)
        old = read("wires", XVI)
        for row in old["panel"]:
            for v in row["values"]:
                self.assertEqual(
                    [
                        wires.endpoints(row["c"], row["r"], row["l"], v["n"], b)
                        for b in range(2 * v["n"] + 1)
                    ],
                    v["upper"],
                )

    def test_ideals(self):
        types = [(24, 21, 1, 2), (30, 24, 2, 2)]
        data = wires.layer_data(types)
        ideals = []
        for heights in product(range(-1, 3), repeat=3):
            if heights[0] < 0 or sorted(heights, reverse=True) != list(heights):
                continue
            ideals.append([v for v in data if v[1] <= heights[v[0]]])
        rng = Random(1791)
        for _ in range(50):
            w = {v: rng.randrange(-50, 51) for v in data}
            self.assertEqual(
                sum(w[v] for v in wires.ideal(w)), max([0] + [sum(w[v] for v in U) for U in ideals])
            )
        for b in range(9):

            def bound(U):
                n = sum(sum(data[v]) for v in U)
                r = sum(sum(data[v][: b + 1]) for v in U)
                return (n + r - 1) // r

            self.assertEqual(max(map(bound, ideals)), wires.mixed(types, b)["price"])


class Arithmetic(TestCase):
    def test_digits(self):
        a = read("digits")
        self.assertEqual(a["total"], comb(a["limit"] - 1, 2))
        self.assertEqual(a["strict"], 1658998858)
        counts = Counter()
        last = 1
        for i, j, z in a["ranges"]:
            self.assertEqual(i, last + 1)
            counts[z] += j - i + 1
            last = j
        self.assertEqual(last, a["limit"])
        bins = Counter()
        for i, row in enumerate(a["decoder"]):
            for j, w in enumerate(row):
                bins[min(a["single"][i], a["single"][j]), int(w)] += (
                    comb(counts[i], 2) if i == j else counts[i] * counts[j]
                )
        self.assertEqual(bins, {(i, j): v for i, j, v, _ in a["transitions"]})
        rng = Random(1741)
        for loops, f in digits.controls():
            raw = [v for b in digits.u.BASES for v in digits.u.observe(loops, b)]
            for _ in range(16):
                (x, _, i), (_, y, j) = rng.sample(a["ranges"], 2)
                score = digits.arrival(
                    raw + digits.u.observe(loops, x) + digits.u.observe(loops, y), f
                )
                self.assertEqual(score, int(a["decoder"][max(i, j)][min(i, j)]))

    def test_duals(self):
        loops = next(c["loops"] for c in rdic.u.charts() if c["centre"] == 3070663)
        for r in read("rdic"):
            self.assertEqual(sorted(len(v) for v in r["cover"]), [12, 61])
            self.assertEqual(sorted(sum(r["cover"], [])), list(range(73)))
            self.assertIsNone(r["meeting"])
            self.assertEqual(r["portable"]["blocked"], 73)
            self.assertEqual(r["portable"]["cover"], r["cover"])
            for c in r["proofs"]:
                rows = [rdic.u.observe(loops, b)[i] for b, i in c["rows"]]
                factor = 1 << (c["arrival"] - 1)
                for j, col in enumerate(zip(*rows)):
                    x = sum(u * v for u, v in zip(c["dual"], col, strict=True))
                    self.assertEqual(x % (2 * factor), factor * (c["functional"] >> j & 1))

    def test_union(self):
        old = read("union", rdic.ARCHIVE)
        a = read("union")
        self.assertEqual(len(a["panels"]), 240)
        self.assertEqual(a["total"]["nodes"], 991)
        for r, t in zip(a["panels"], old["panels"], strict=True):
            self.assertEqual(r["sparse"], 1 + 2 * len(t["terms"]))
            self.assertEqual(
                r["checks"], 256 + len(t["terms"]) * (1 << (8 - t["neutral"].bit_count()))
            )

    def test_sieve(self):
        fox.reduction()
        m = 12
        with TemporaryDirectory() as d:
            rows = check_output(
                [fox.build(d, "fox", Path(fox.__file__).parent), str(m)], text=True
            ).splitlines()
        kept = {tuple(map(int, row.split()[:3])) for row in rows[:-1]}
        for b, c, d in product(range(-2 * m, 2 * m + 1), range(-m, m + 1), range(1, m + 1)):
            if gcd(b, c, d) > 1:
                continue
            A, B, C = fox.quadratic(b, c, d)
            v = B * B - 4 * A * C
            if v < 0 or isqrt(v) ** 2 != v:
                continue
            if A:
                roots = {Fraction(-B + h, 2 * A) for h in (isqrt(v), -isqrt(v))}
            elif B:
                roots = {Fraction(-C, B)}
            else:
                self.assertTrue(C)
                continue
            for a in roots:
                x, z, y = fox.block(a, b, c, d)
                self.assertEqual(x * y, z * z)
                if (b, c, d) not in kept:
                    self.assertTrue(
                        any(
                            (
                                d % p
                                and A % p
                                and any(
                                    pow(
                                        int(q.numerator * pow(q.denominator, -1, p)) % p,
                                        (p - 1) // 2,
                                        p,
                                    )
                                    == p - 1
                                    for q in (3 * d * x, 3 * d * y)
                                )
                            )
                            for p in (5, 7, 11, 13, 17, 19, 23, 29, 31)
                        )
                    )
        r = read("fox")
        self.assertEqual((r["roots"], r["split"]), (3931, []))
        for v, w, b, c, d, _, minor in r["records"]:
            a = Fraction(v, w)
            x, z, y = fox.block(a, b, c, d)
            self.assertEqual(x * y, z * z)
            self.assertFalse(fox.square(3 * d * x) and fox.square(3 * d * y))
            self.assertFalse(fox.square(minor))


class Programs(TestCase):
    def test_curves(self):
        a = read("compiler")
        old = read("compiler", XVI)
        self.assertEqual(len(a["curves"]), 511)
        self.assertEqual(
            [[r[:4] for r in v] for v in a["curves"]], [[r[:4] for r in v] for v in old["curves"]]
        )
        self.assertEqual(Counter(t[-1] for t in a["changes"]), {1: 374, 2: 32, 3: 1})
        self.assertEqual(len(a["programs"]), 59)
        rng = Random(1701)
        for q in a["programs"] + [a["example"]]:
            x, y = ([rng.randrange(-20, 21) for _ in range(9)] for _ in (0, 1))
            self.assertEqual(
                compiler.execute(q, x, y),
                [
                    sum(x[i // 3 * 3 + k] * y[3 * k + i % 3] for k in range(3))
                    for i in range(9)
                    if q["mask"] >> i & 1
                ],
            )
            self.assertEqual(q["products"], sum(op == "*" for op, _, _ in q["ops"]))
            self.assertEqual(len(q["ops"]), q["products"] + q["adds"])
        from composition.seven.forest import verify

        for r in read("forest").values():
            self.assertEqual(verify(r["stages"]), r["cost"])

    def test_walsh(self):
        a = read("walsh")
        self.assertEqual((a["best"], a["both"], a["low"]), (26, 0, 0))
        for k, c in [("ordinary", 56), ("mixed", 60)]:
            q = walsh.x.Program(16)
            q.ops = a[k]["ops"]
            q.outputs = a[k]["outputs"]
            q.check()
            self.assertEqual(len(q.ops), c + 16)

    def test_bits(self):
        a = read("trees")
        rule = read("schedule_pilot")["trees"]["measurements"]
        raw = sum(1 << j for j in rule["raw"])
        ps = list(trees.l.placements())
        parity = [sum(1 << i for i in v) for v in rule["parity"]]
        miss = []
        diffs = set()
        for k, edges in a["conflicts"].items():
            for i, j, u, v in edges:
                self.assertEqual(u, v)
                x = trees.pack(ps[i][1]) ^ trees.pack(ps[j][1])
                self.assertTrue(x & raw)
                diffs.add(x)
                if not any((x & m).bit_count() % 2 for m in parity):
                    miss.append([i, j])
        self.assertEqual(len(miss), 2)
        self.assertEqual(sorted(diffs), a["differences"])
        self.assertEqual(a["adaptive"], [[2, 1, 19256], [4, 2, 689]])
        self.assertEqual(trees.refit_cost(set(rule["differences"]) | diffs), a["refit"])
        example = a["examples"]["patch"]
        self.assertIn(example["ids"], miss)
        for i, k in zip(example["ids"], example["programs"]):
            self.assertEqual(
                trees.l.schedule(
                    tuple(example["config"][:2] + [tuple(example["config"][2])]), ps[i][0]
                )["core"],
                k["core"],
            )

    @staticmethod
    def direct(events):
        # Backwards DP, independent of group histograms and both transforms.
        g, roots, _ = schedules.p.graph()
        work = schedules.t.compile_batch(g, roots, [])[1]
        paid = schedules.unions(work)
        full = (1 << 14) - 1
        survivors = [0] * (full + 1)
        for f, n in events.items():
            s = full ^ f
            while True:
                survivors[s] += n
                if not s:
                    break
                s = (s - 1) & ~f
        dp = [(0, 0)] * (full + 1)
        for s in reversed(range(full)):
            if survivors[s]:
                options = [
                    (dp[s | 1 << j], (work[j] & ~paid[s]).bit_count())
                    for j in range(14)
                    if not s >> j & 1
                ]
                dp[s] = (
                    min(c[0] for c, _ in options) + survivors[s],
                    min(c[1] + u * survivors[s] for c, u in options),
                )
        return dp[0]

    def test_trades(self):
        a = read("schedules")
        for r in a["matched"]:
            labels = r["active"]
            hist = []
            for j in range(2):
                counts = schedules.trade(labels[:-2], j)
                f = Counter()
                for q, v in counts.items():
                    mask = sum(bool(x) << i for i, x in enumerate(schedules.p.constraints(q)))
                    f[mask] += v
                hist.append(f)
            for mode in ("unit", "nodes"):
                self.assertGreater(r["orders"][mode]["excess"], 0)
            # Sum over actual subsets of every failure set.
            delta = Counter()
            for sign, f in zip((1, -1), hist):
                for m, w in f.items():
                    s = m
                    while True:
                        delta[s] += sign * w
                        if not s:
                            break
                        s = (s - 1) & m
            common = sum(1 << (j - 1) for j in labels[:-2])
            self.assertEqual({s for s, x in delta.items() if x}, {common | 16, common | 1024})
            if len(labels) == 14:
                for k, events in enumerate([*hist, hist[0] + hist[1]]):
                    prices = self.direct(events)
                    for tag, x in zip(("unit", "nodes"), prices):
                        self.assertEqual(x, r["orders"][tag]["plans"][k]["cost"])
            if len(labels) <= 6:

                def cost(f, p):
                    return sum(
                        v * next(j for j, k in enumerate(p, 1) if m >> (k - 1) & 1)
                        for m, v in f.items()
                    )

                self.assertEqual(
                    [
                        min(cost(f, p) for p in permutations(labels))
                        for f in [*hist, sum(hist, Counter())]
                    ],
                    [u["cost"] for u in r["orders"]["unit"]["plans"]],
                )
        for r in a["fresh"].values():
            for mode in schedules.MODES:
                self.assertLessEqual(r[mode]["exact"]["cost"], r[mode]["greedy"]["cost"])
            self.assertEqual(r["calibrated"]["entries"], 159400)

    def test_comparison_coordinates(self):
        rng = Random(1709)
        for m in range(1, 8):
            weights = [[rng.randrange(-5, 6) for _ in range(1 << m)] for _ in range(m)]
            base, c = comparisons.encode(weights)
            self.assertEqual(len(c), m * (1 << (m - 1)) - (1 << m) + 1)

            def price(order):
                total = mask = 0
                for j in order:
                    total += weights[j][mask]
                    mask |= 1 << j
                return total

            candidates = [(price(order), order) for order in permutations(range(m))]
            score, order, n = comparisons.solve(m, c)
            self.assertEqual((score + base, order), min(candidates))
            self.assertEqual(n, sum(x == score + base for x, _ in candidates))
            potential = [rng.randrange(100) for _ in range(1 << m)]
            shifted = [
                [v + potential[s | 1 << j] - potential[s] for s, v in enumerate(row)]
                for j, row in enumerate(weights)
            ]
            self.assertEqual(comparisons.encode(shifted), (base + potential[-1] - potential[0], c))
        a = read("schedules")
        for r in read("comparisons"):
            self.assertEqual(r["length"], 98305)
            expected = a["fresh"][r["batch"]][r["mode"]]
            self.assertEqual(
                (r["base"] + r["delta"], r["ties"]), (expected["exact"]["cost"], expected["ties"])
            )

    def test_forward(self):
        a = read("execution")
        self.assertEqual(a["cap"], 1 + min(range(24), key=lambda j: sum(a["cv"][j])))
        self.assertEqual(a["plan"], [0, 6, 9, 14, 18])
        for k, v in a["totals"].items():
            self.assertEqual(v, sum(r["prices"][k] for r in a["streams"]))
        for r in read("primes"):
            self.assertTrue(
                all(
                    len(v["constants"]) == 16 and v["hits"] <= r["oracle"]
                    for v in r["selected"].values()
                )
            )
            frozen = next(
                s["selected"]["union"]["constants"]
                for s in read("primes", XVI)
                if s["degree"] == r["degree"] and s["start"] == 752
            )
            self.assertEqual(r["selected"]["frozen"]["constants"], frozen)

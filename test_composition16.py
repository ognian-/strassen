"""Independent checks for Campaign XVI."""

import json
from collections import Counter
from itertools import product
from math import gcd, isqrt, comb
from random import Random
from fractions import Fraction
from unittest import TestCase
from composition.campaign16 import ARCHIVE
from composition.campaign15 import ARCHIVE as XV
from composition.sixteen import (
    compiler,
    matrix,
    wires,
    rdic,
    digits,
    walsh,
    fox,
    transport,
)
from composition.fifteen.hybrid import execute
from composition.shared import Circuit
from composition.cancellation import trace
from composition.geometry import basis
from test_composition10 import cpp


def read(name, archive=ARCHIVE):
    return json.loads((archive / (name + ".json")).read_text())


class Projections(TestCase):
    def test_extensions(self):
        # Compare point removal to a search over every productive extension.
        # fits() uses all pairs of classes, with no pruning by leading gains.
        driver = r"""
#define XVI_MATRIX_LIBRARY
#include "../sixteen/matrix.cpp"
int main(){
  unsigned long long m;
  Basis units;
  for(int j=0;j<9;j++)units.add(1u<<j);
  while(std::cin>>m){
    std::vector<Matrix>w={m},piv;
    for(int j=1;j<9;j++){std::cin>>m;w.push_back(m);}
    Matrix span[512]={};
    Basis inside;
    for(int j=0;j<9;j++){
      piv.push_back(reduce(w[j],piv));
      std::sort(piv.rbegin(),piv.rend());
      for(int i=0;i<1<<j;i++){
        int k=i+(1<<j);
        span[k]=span[i]^w[j];
        if(one(span[k]))inside.add(k);
      }
    }
    std::map<Matrix,Family> f;
    for(int i=1;i<512;i++)if(mrank(span[i])==2&&outside(inside,i))
      catalogue(span[i],i,piv,f,inside);
    if(f.size()>21||inside.rank>=3){std::cout<<"0 0 0 0\n";continue;}
    auto a=singles,b=pairs16;
    bool ok=extend16(f,inside,w,units);
    bool truth=false;
    for(auto &[key,g]:f){
      auto p=piv;
      p.push_back(key);
      std::sort(p.rbegin(),p.rend());
      Counts stats;
      if(fits(p,stats)){truth=true;break;}
    }
    std::cout<<ok<<" "<<truth<<" "<<(a<singles)<<" "<<(b<pairs16)<<"\n";
  }
}
"""
        rng = Random(1616)
        fixtures = []
        flags = []
        for i in range(120):
            labels = ([1, 1, 2, 2, 3, 3, 5, 6, 7], [0, 0, 1, 1, 1, 3, 5, 6, 7])[i % 2]
            points = []
            for _ in range(12):
                a, b = rng.randrange(1, 128), rng.randrange(1, 128)
                points.append(sum(b << (9 * j) for j in range(7) if a >> j & 1))
            if len(basis(points)) != 12:
                continue
            w = points[3:]
            for j, m in enumerate(labels):
                for h in range(3):
                    if m >> h & 1:
                        w[j] ^= points[h]
            if i % 4 >= 2:
                w[-1] = sum(rng.randrange(128) << (9 * j) for j in range(7))
            if len(basis(w)) == 9:
                fixtures.append(w)
                flags.append(i % 4 < 2)
        counts = Counter()
        for line, planted in zip(cpp(driver, fixtures), flags, strict=True):
            actual, exact, point, pair = map(int, line.split())
            self.assertEqual(actual, exact)
            if point or pair:
                if planted:
                    self.assertTrue(exact)
                counts[point, exact] += 1
        self.assertEqual(len(counts), 4, counts)
        self.assertGreater(min(counts.values()), 5)

    def test_population(self):
        prev = matrix.residual()
        now = read("matrix")
        self.assertEqual(sum(map(len, prev.values())), 255877)
        for k, r in now.items():
            self.assertEqual(len(prev[k]), r["stats"][0])
            self.assertEqual(len(set(prev[k]) - set(r["excluded"])), r["left"])
            self.assertEqual(r["left"] + len(r["excluded"]), len(prev[k]))
            self.assertEqual(r["stats"][4], sum(r["stats"][-2:]))
        self.assertEqual(sum(len(r["excluded"]) for r in now.values()), 55009)
        self.assertEqual(sum(r["left"] for r in now.values()) + 23018, 223886)

    def test_transport(self):
        panel = read("transport")
        cases = [row[2] for v in panel.values() for row in v["graphs"]]
        self.assertEqual(len(cases), 576)
        self.assertEqual(
            Counter((s[0] > 0) - (s[0] < 0) for c in cases for s in c), {0: 48, 1: 3711}
        )
        original = json.loads((transport.b.TEN / "transport.json").read_text())
        for k in ("107", "364"):
            _, w, h = transport.b.data(original[k])
            self.assertEqual(
                [(list(ids), mask) for ids, mask, _ in transport.subgraphs(w, h)],
                [(ids, mask) for ids, mask, _ in panel[k]["graphs"]],
            )


class Programs(TestCase):
    def test_full(self):
        full = read("full")
        hosts, _ = compiler.library()
        self.assertEqual(full["prices"], [66] * 41)
        for host, idx in zip(hosts, full["links"], strict=True):
            costs = []
            for j, (k, rows) in enumerate(zip(idx, zip(*host), strict=True)):
                p = full["programs"][k]
                self.assertGreaterEqual(p["alphabet"], 417)
                c = Circuit(0, tuple(map(tuple, p["gates"])), tuple(p["outputs"]))
                trace(c, rows)
                if j == 2:
                    c = c.transpose(9)
                    trace(c, tuple(zip(*rows)))
                costs.append(len(c.gates))
            self.assertEqual(sum(costs), 66)

    def test_hybrid(self):
        panel = read("hybrid")
        self.assertEqual(len(panel["frontier"]), 59)
        rng = Random(1617)
        for r in panel["frontier"] + [panel["example"]]:
            self.assertEqual(r["adds"], sum(k == "+" for k, *_ in r["ops"]))
            self.assertEqual(r["products"] + r["adds"], len(r["ops"]))
            for _ in range(10):
                a, b = [[rng.randrange(-100, 101) for _ in range(9)] for j in range(2)]
                result = [
                    sum(a[3 * i + t] * b[3 * t + j] for t in range(3))
                    for i, j in product(range(3), repeat=2)
                    if r["mask"] >> (3 * i + j) & 1
                ]
                self.assertEqual(execute(r, a, b), result)
        self.assertEqual(len(panel["alternatives"]), 97)
        self.assertEqual(panel["example"]["added"], 4)

    def test_frontier(self):
        a, b = read("compiler", XV), read("compiler")
        self.assertEqual([[r[:-1] for r in q] for q in b["curves"]], a["curves"])
        self.assertEqual(b["counts"]["triples"], 2421)

    def test_mixed(self):
        r = read("walsh")
        self.assertEqual((r["ordinary"], r["projected"]), (28, 27))
        w = r["witness"]
        q = walsh.x.Program(16)
        q.ops = list(map(tuple, w["operations"]))
        q.outputs = w["outputs"]
        q.check()
        self.assertEqual(sum(w["cross"] in map(abs, t[:2]) for t in q.ops), 4)
        self.assertEqual(len(q.ops), 63 + 16)

    def test_execution(self):
        r = read("execution")
        self.assertEqual(r["adaptive"], [4, 5])
        self.assertEqual(r["choice"], [5, 5])
        for stream in r["streams"]:
            for key, mode in [("visits", "adaptive"), ("probes", "policy")]:
                idx = 0
                total = stream["training"]
                for i, (a, b, c, d, rule) in enumerate(stream["batches"]):
                    if i == idx:
                        total += a + b
                        flag = rule
                        idx += r["adaptive" if key == "visits" else "choice"][int(rule)]
                    self.assertEqual(
                        i in stream[key],
                        i == idx - r["adaptive" if key == "visits" else "choice"][int(flag)],
                    )
                    total += d if flag else c
                self.assertEqual(total, stream["costs"][mode])
        self.assertEqual([x["selected"]["union"]["hits"] for x in read("primes")], [96, 90, 92, 64])


class Records(TestCase):
    def test_partition(self):
        grid = set(product(range(1, 7), repeat=2))
        group = {p for p in grid if p[0] <= 4} | {(5, 1)}
        split = [group, grid - group]
        self.assertEqual(wires.record_bounds(split, 7, 7), (3, 3))
        self.assertEqual(wires.record_bounds(split, 7, 8), (2, 2))
        self.assertEqual(wires.record_bounds([grid], 2, 1), (26, 26))
        self.assertEqual(wires.record_bounds(split, 15, 0), (25**15, 25**15))
        self.assertEqual(wires.record_bounds(split, 20, 40), (1, 1))
        with self.assertRaises(ValueError):
            wires.record_bounds([grid, group], 1, 0)
        p = read("wires")
        for item in p["panel"]:
            c, r, k = (item[key] for key in ("c", "r", "l"))
            for v in item["values"]:
                n = v["n"]
                core = next(wires.series(c, r, k, n))
                for b, cost in enumerate(v["upper"]):
                    if b * (c - r) <= (n - b) * (r - 1):
                        self.assertEqual(cost, v["whole"][b])
                    if b >= n:
                        self.assertEqual(cost, (core[-1] + core[b] - 1) // core[b])

    def test_complete_table(self):
        v = read("wires")
        self.assertEqual((len(v["panel"]), len(v["open"]), len(v["gaps"])), (84, 0, 38))
        for p in v["panel"]:
            c, r, lx = (p[k] for k in ("c", "r", "l"))
            for data in p["values"]:
                n = data["n"]
                for j, (a, b) in enumerate(zip(data["upper"], data["lower"], strict=True)):
                    # Control both candidate endpoint ratios by counting
                    # the positions of degree two and then degree one.
                    vals = []
                    for m, t in ((c, r), (c + lx, r + lx)):
                        count = sum(
                            comb(n, k) * (m - t) ** k * comb(n - k, i) * (t - 1) ** i
                            for k in range(min(n, j // 2) + 1)
                            for i in range(min(n - k, j - 2 * k) + 1)
                        )
                        vals.append((m**n + count - 1) // count)
                    self.assertEqual((a, b), (max(vals), max(vals)))
        self.assertEqual(wires.core([6, 6, 6, 6, 1, 0]), (25, 22, [24]))

    def test_layers(self):
        # A small flagged alphabet with constant, one dependent triple,
        # and a coloop. Check every nonempty symmetric restriction directly.
        code = [[1, 0, 0, 0], [1, 1, 0, 0], [1, 2, 0, 1], [1, 0, 1, 0]]
        for n in (1, 2, 3):
            values = list(product(range(4), repeat=n))
            for j in range(2 * n + 1):
                forms = [w for w in values if sum((0, 1, 1, 2)[i] for i in w) <= j]
                cols = []
                for v in values:
                    column = []
                    for w in forms:
                        z = 1
                        for a, b in zip(v, w):
                            z = z * code[a][b] % 7
                        column.append(z)
                    cols.append(column)
                score = 0
                for m in range(1, 2 << n):
                    part = [x for v, x in zip(values, cols) if m >> v.count(3) & 1]
                    rk = wires.modular_rank(part, 7)
                    score = max(score, (len(part) + rk - 1) // rk)
                    if m & (m + 1) == 0:
                        self.assertEqual(rk, list(wires.series(3, 2, 1, n))[m.bit_count() - 1][j])
                rec = wires.scan(3, 2, 1, n)[-1]
                self.assertLessEqual(score, rec["upper"][j])
                self.assertGreaterEqual(score, rec["lower"][j])

    def test_tilt(self):
        from math import log2, sqrt

        p = read("rates")
        row = next(v for v in p["panel"] if (v["c"], v["r"], v["l"]) == (24, 21, 1))
        self.assertAlmostEqual(
            float(row["values"][20][-1]), log2(24 / (20 + 2 * sqrt(3))), places=11
        )
        for c, r, k in wires.population():
            for j in range(11):
                t = Fraction(j, 10)
                theta = min(1, (c + k * (c - r) * t) / (c + k))
                g = 1 + (r - 1) * t + (c - r) * t * t
                a = (theta + (r - theta) * t + (c - r) * t * t) / c
                b = (1 - theta + (k - 1 + theta) * t) / k
                self.assertEqual(min(a, b), min(g / c, (g + k * t) / (c + k)))


class Observations(TestCase):
    def test_sieve(self):
        rows = []
        for d in range(1, 33):
            for b, c in product(range(-32, 33), repeat=2):
                if gcd(b, c, d) != 1:
                    continue
                a, h, k = fox.quadratic(b, c, d)
                z = h * h - 4 * a * k
                if z >= 0 and isqrt(z) ** 2 == z:
                    rows.append((b, c, d, isqrt(z)))
        panel = read("fox")
        self.assertEqual(
            sorted(fox.analyze(rows)["records"]),
            sorted(v for v in panel["records"] if max(abs(v[2]), abs(v[3]), v[4]) <= 32),
        )
        self.assertEqual(panel["roots"], 2042)
        self.assertFalse(panel["split"])

    def test_minor(self):
        def det(rows):
            z = 1
            for i, row in enumerate(rows):
                k = next((k for k in range(i, len(rows)) if rows[k][i]), None)
                if k is None:
                    return 0
                if k != i:
                    rows[k], rows[i] = rows[i], rows[k]
                    z *= -1
                row = rows[i]
                z *= row[i]
                for h in range(i + 1, len(rows)):
                    m = Fraction(rows[h][i], row[i])
                    rows[h] = [x - m * y for x, y in zip(rows[h], row)]
            return z

        pencil = fox.pencil()
        for a, q, b, c, d, i, z in read("fox")["records"]:
            g = pencil(a, b * q, c * q, d * q)
            self.assertEqual(det([r[:i] + r[i + 1 :] for r in g[:i] + g[i + 1 :]]), z)
            self.assertEqual(det(g), 0)
            self.assertTrue(z < 0 or isqrt(z) ** 2 != z)

    def test_digits(self):
        v = read("digits")
        self.assertEqual(v[0]["runs"], v[1]["runs"])
        for r in v:
            counts = Counter()
            start = 2
            for a, b, k in r["runs"]:
                self.assertEqual(a, start)
                counts[str(k)] += b - a + 1
                start = b + 1
            self.assertEqual(counts, r["totals"])
            self.assertEqual(start, 13631489)
        n = 3085553
        names = read("digits", digits.XII)[str(n)]["components"]
        for r in v:
            loops = digits.x.rebase(n, names, r["deleted"])
            old = [x for b in digits.u.BASES for x in digits.u.observe(loops, b)]
            for a, b, t in r["runs"][::233]:
                for k in (a, b):
                    levels = digits.u.flags(digits.u.reduce_flags(old + digits.u.observe(loops, k)))
                    self.assertEqual(
                        t,
                        next(
                            (
                                j + 1
                                for j, g in enumerate(levels)
                                if not rdic.prev.outside(g, r["functional"])
                            ),
                            4,
                        ),
                    )

    def test_residuals(self):
        loops = next(c["loops"] for c in rdic.u.charts() if c["centre"] == 3070663)
        axes = (*rdic.u.BASES, 3)
        obs = {k: rdic.u.observe(loops, k) for k in (*axes, 53)}
        for p in read("rdic"):
            k = p["level"]
            pool = (
                read("rdic", rdic.XIV)[k - 4]["trained"] + read("rdic", rdic.XIII)[k - 4]["library"]
            )
            lib = basis(c["functional"] for c in pool)
            self.assertEqual(len(lib), p["rank"])
            proofs = [p["proofs"][i] for i in p["minimum"]]
            self.assertEqual(len(proofs), 2)
            for c in proofs:
                for i in range(len(loops)):
                    self.assertEqual(
                        sum(v * obs[b][h][i] for v, (b, h) in zip(c["dual"], c["rows"])) % 4,
                        2 * ((c["functional"] >> i) & 1),
                    )
            for m, drop, *_ in p["missed"]:
                src = [axes[i] for i in rdic.indices(m)] + [53]
                groups = [{(b, j): r for j, r in enumerate(obs[b]) if [b, j] != drop} for b in src]
                rows = {i: v for g in groups for i, v in g.items()}
                sep = basis(
                    v
                    for g in groups
                    for v in rdic.u.flags(rdic.u.reduce_flags(list(g.values()), depth=k))[-1]
                )
                joint = rdic.u.flags(rdic.u.reduce_flags(list(rows.values()), depth=k))[-1]
                self.assertEqual(len(joint), 1 + len(sep))
                self.assertEqual(len(basis(joint + lib)), 1 + len(basis(sep + lib)))
                self.assertTrue(
                    any(
                        all(obs[b][j] in rows.values() for b, j in c["rows"])
                        and rdic.prev.outside(sep, c["functional"])
                        for c in proofs
                    )
                )
                z = p["modulo"]["53"][1]
                self.assertTrue(rdic.prev.outside(basis(sep + lib), z))
                self.assertFalse(rdic.prev.outside(basis(joint + lib), z))
            self.assertEqual(p["fresh"]["58"]["miss"], 73)
            self.assertIsNone(p["modulo"]["both"])

    def test_affine(self):
        self.assertIsNone(rdic.affine([([3], 1), ([3], 0)], 2))
        rng = Random(1644)
        for _ in range(50):
            parts = [(basis(rng.sample(range(1, 64), 4)), rng.randrange(64)) for i in range(3)]
            common = {
                x for x in range(64) if all(not rdic.prev.outside(span, x ^ v) for span, v in parts)
            }
            result = rdic.affine(parts, 6)
            if result:
                self.assertEqual(1 << result[0], len(common))
                self.assertIn(result[1], common)
            else:
                self.assertFalse(common)

    def test_union(self):
        v = read("union")
        self.assertEqual(v[-1]["queries"], 61440)
        self.assertEqual(v[-1]["nonzero"], 3151)
        self.assertEqual([x["tree"] for x in v], [251, 474, 991, 1928, 3912, 15265, 61506])
        self.assertEqual(rdic.union({}, ARCHIVE), v)

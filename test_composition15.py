"""Independent finite checks for the XV claims and replay of archived witnesses."""

import json
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
from random import Random
from unittest import TestCase

from composition.campaign14 import ARCHIVE as XIV
from composition.campaign15 import ARCHIVE
from composition.fifteen import (
    compiler,
    execution,
    fox,
    hybrid,
    matrix,
    rdic,
    transport,
    walsh,
    wires,
)
from composition.geometry import basis, indices
from test_composition10 import cpp


def read(name, archive=ARCHIVE):
    return json.loads((archive / (name + ".json")).read_text())


class Plans(TestCase):
    def test_execute(self):
        programs = read("hybrid")
        self.assertEqual(len({r["mask"] for r in programs}), 59)
        rng = Random(153)
        for _ in range(10):
            a, b = [[rng.randrange(-999, 1000) for i in range(9)] for j in range(2)]
            target = [
                sum(a[3 * i + t] * b[3 * t + j] for t in range(3))
                for i, j in product(range(3), repeat=2)
            ]
            for r in programs:
                self.assertEqual(hybrid.execute(r, a, b), [target[k] for k in indices(r["mask"])])

    def test_inclusions(self):
        v = read("search")
        self.assertEqual(
            (len(v["prices"]), v["prices"].count(66), min(v["prices"])), (1603, 41, 66)
        )
        for q in v["cases"]:
            p = q["certificate"]["order"]
            self.assertEqual(sorted(p), list(range(23)))
            for i, j in enumerate(p):
                self.assertFalse(v["ref"][j] & ~q["target"][i])

    def test_hybrids(self):
        panel = read("compiler")
        old = read("compiler", XIV)
        hosts, _ = compiler.library()
        lib = panel["bases"]
        self.assertEqual(len(lib), 97)
        savings = Counter(
            min(3 * m.bit_count(), row[0]) - min(v[0] for v in curve)
            for m, (row, curve) in enumerate(zip(old["baseline"], panel["curves"], strict=True), 1)
        )
        self.assertEqual(savings, {0: 480, 1: 31})
        for pairs in lib:
            for i, j in product(range(3), repeat=2):
                self.assertEqual(sum(a[i] * b[j] for a, b in pairs), i == j)
        for mask, lines in enumerate(panel["curves"], 1):
            for prods, adds, lo, hi, h, m, path, saved in lines:
                if h == -1:
                    self.assertEqual([prods, adds], [mask.bit_count() * 3, mask.bit_count() * 2])
                    continue
                self.assertEqual(m & mask, m)
                active = [
                    (compiler.orient(a), compiler.orient(b))
                    for a, b, v in hosts[h]
                    if any(v[k] for k in indices(m))
                ]
                delta = next(
                    (v for a, b, v in old["certificates"][h]["cubes"] if a & m == a and not m & b),
                    [0] * 4,
                )
                core = old["baseline"][m - 1]
                extra = set()
                hits = 0
                for k, idx in path:
                    self.assertTrue((mask ^ m) >> k & 1)
                    for a, b in lib[idx]:
                        pair = (
                            compiler.embed(a, 0, k // 3),
                            compiler.embed(compiler.orient(b), 1, k % 3),
                        )
                        hits += pair in active
                        for axis, v in enumerate(pair):
                            if sum(map(abs, v)) > 1 and v not in [w[axis] for w in active]:
                                self.assertEqual(sum(map(abs, v)), 2)
                                extra.add((axis, v))
                self.assertEqual(hits, saved)
                self.assertEqual(len(active) + 3 * (mask ^ m).bit_count() - saved, prods)
                self.assertEqual(
                    sum(core[1:]) + sum(delta[1:]) + len(extra) + 2 * (mask ^ m).bit_count(), adds
                )
        self.assertEqual(panel["prices"]["64"]["wins"], 54)

    def test_frames(self):
        v = read("transport")
        graphs = [g for q in v.values() for g in q["graphs"]]
        self.assertEqual(len(graphs), 531)
        self.assertEqual(
            Counter((s[0] > 0) - (s[0] < 0) for g in graphs for s in g["cases"]), {1: 1488, 0: 4}
        )
        self.assertEqual(json.loads(json.dumps(transport.run({}, ARCHIVE))), v)

    def test_two_gates(self):
        v = read("walsh")
        self.assertEqual(v["stats"][0], sum(v["stats"][1:3]))
        for tag, w in v["examples"].items():
            self.assertEqual(w["cost"], 28)
            if tag == "chain":
                self.assertIn(len(w["ops"]) - 2, map(abs, w["ops"][-1][:2]))
            for name in ("circuit", "single"):
                c = w[name]
                p = walsh.x.Program(16)
                p.ops = list(map(tuple, c["ops"]))
                p.outputs = c["outputs"]
                p.check()
                self.assertEqual(len(p.ops), 72)

    def test_probes(self):
        v = read("execution")
        old = read("execution", XIV)["streams"]
        self.assertEqual(execution.train(old, 5)[1], v["policies"]["fit"])
        plan = v["policies"]["fit"] + [24]
        self.assertEqual(max(j - i for i, j in zip(plan, plan[1:])), 5)
        for r in v["streams"]:
            for name, ids in v["policies"].items():
                price = r["training"]
                for j, (a, b, c, d, live) in enumerate(r["batches"]):
                    if j in ids:
                        price += a + b
                        use = live
                    price += d if use else c
                self.assertEqual(price, r["prices"][name])
        self.assertEqual(sum(r["prices"]["fit"] for r in v["streams"]), 425326)
        self.assertEqual(
            [r["selected"]["frozen"]["hits"] for r in read("primes")], [93, 83, 72, 82]
        )


class Matrix(TestCase):
    def test_counts(self):
        prior = matrix.residual()
        now = read("matrix")
        for k, r in now.items():
            self.assertEqual(len(prior[k]), r["stats"][0])
            self.assertEqual(len(set(prior[k]) - set(r["excluded"])), r["left"])
            self.assertEqual(len(r["excluded"]) + r["left"], len(prior[k]))
        self.assertEqual(sum(len(r["excluded"]) for r in now.values()), 93165)
        self.assertEqual(sum(r["left"] for r in now.values()) + 23018, 278895)
        self.assertEqual(13 * comb(23, 14) - 278895, 10344575)

    def test_extensions(self):
        # No catalogue shortcut in this oracle. Group every rank-one
        # point by its coset and rank the entire union for each triple.
        driver = r"""
#define XV_MATRIX_LIBRARY
#include "../fifteen/matrix.cpp"
int main(){
    std::vector<Matrix> w;
    Basis coords;
    for(int j=0;j<9;j++)coords.add(1u<<j);
    unsigned long long m;
    while(std::cin>>m){
        w.clear(); w.push_back(m);
        for(int i=1;i<9;i++){std::cin>>m;w.push_back(m);}
        std::vector<Matrix> piv;
        Basis inside;
        Matrix span[512]={};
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
        Basis low=inside;
        for(int i=1;i<512;i++)if(mrank(span[i])==2&&outside(inside,i)){
            catalogue(span[i],i,piv,f,inside);
            low.add(i);
        }
        bool ok=low.rank>=5&&(inside.rank>=2||joint(f,inside))&&complete(f,inside,w,coords);
        std::cout<<ok<<" "<<f.size()<<" "<<found<<" "<<eliminated<<"\n";
    }
}
"""
        rng = Random(1525)
        grids = {
            d: [
                sum((j if i >> h & 1 else 0) << (9 * h) for h in range(d))
                for i, j in product(range(1, 1 << d), repeat=2)
            ]
            for d in (5, 7)
        }
        fixtures = []
        answers = []
        for trial in range(160):
            points = grids[7 if trial % 4 else 5]
            if trial % 4:
                p = rng.sample(points, 12)
                if len(basis(p)) != 12:
                    continue
                rows = [
                    p[i + 3] ^ sum_xor(p[j] for j in indices(m))
                    for i, m in enumerate([3, 5, 6, 7, 1, 2, 3, 4, 5])
                ]
                if trial % 4 == 2:
                    # Destroy a singleton representative while preserving
                    # the five repeated productive labels of the planted plane.
                    rows[3] = sum(rng.randrange(128) << (9 * j) for j in range(7))
            else:
                rows = [sum(rng.randrange(32) << (9 * j) for j in range(5)) for _ in range(9)]
            piv = sorted(basis(rows), reverse=True)
            if len(piv) != 9:
                continue
            groups = defaultdict(list)
            for x in points:
                m = x
                for y in piv:
                    m = min(m, m ^ y)
                groups[m].append(x)
            inside = groups.pop(0, [])
            u = len(basis(inside))
            labels = [k for k, g in groups.items() if len(g) > 1 and len(basis(inside + g)) > u + 1]
            if u >= 3 or len(labels) > 21:
                continue

            def span(keys):
                return len(basis(inside + [v for k in keys for v in groups.get(k, [])]))

            if any(span({a, b, a ^ b}) >= 7 for a, b in combinations([0, *labels], 2)):
                continue
            ok = any(
                span({a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c}) == 12
                for a, b, c in combinations(labels, 3)
                if a ^ b != c
            )
            if trial % 2:
                self.assertTrue(ok)
            fixtures.append(rows)
            answers.append([int(ok), len(labels)])
        self.assertEqual({x for x, _ in answers}, {0, 1})
        self.assertGreater(min(Counter(x for x, _ in answers).values()), 15)
        output = [list(map(int, r.split())) for r in cpp(driver, fixtures)]
        self.assertEqual([r[:2] for r in output], answers)
        self.assertEqual(output[-1][2], sum(k for k, _ in answers))
        self.assertGreater(output[-1][3], 0)


def sum_xor(values):
    out = 0
    for v in values:
        out ^= v
    return out


class Arithmetic(TestCase):
    def test_digits(self):
        for r in read("digits")["groups"]:
            self.assertEqual(len(r["minimal"]), 12)
            self.assertEqual(sum(v[1] for v in r["by_size"]), 1)
            self.assertEqual(r["small"][-1], [[1, 2]])
            self.assertEqual(r["full"], [35, 35])

    def test_modular_witnesses(self):
        data = read("rdic")
        tables = {c["centre"]: c["loops"] for c in rdic.u.charts()}
        tot = [Counter(), Counter()]
        for r, old, seed in zip(data, read("rdic", XIV), read("rdic", rdic.XIII), strict=True):
            obs = {}
            pool = seed["library"] + old["trained"]
            q = 1 << r["level"]
            axes = (*rdic.u.BASES, old["base"])
            for h, g in enumerate(r["groups"]):
                tot[h].update(g["totals"])
                for m, b, drop, mode, proof in g["repairs"]:
                    keys = [axes[i] for i in indices(m)] + [b]
                    for k in keys:
                        if k not in obs:
                            obs[k] = rdic.u.observe(tables[r["centre"]], k)
                    available = {
                        (k, j): v for k in keys for j, v in enumerate(obs[k]) if [k, j] != drop
                    }
                    if isinstance(mode, int):
                        c = pool[mode]
                        values = {v: k for k, v in available.items()}
                        terms = proof.copy()
                        for (k, i), z in zip(c["rows"], c["dual"], strict=True):
                            if k not in obs:
                                obs[k] = rdic.u.observe(tables[r["centre"]], k)
                            if obs[k][i] in values:
                                terms.append(
                                    [*values[obs[k][i]], z * (1 << (r["level"] - c["arrival"]))]
                                )
                        target = c["functional"]
                    else:
                        code, target, terms = proof
                        self.assertEqual(
                            sum_xor(pool[i]["functional"] for i in indices(code)), target
                        )
                    rows = [available[k, j] for k, j, _ in terms]
                    for t, col in enumerate(zip(*rows)):
                        self.assertEqual(
                            sum(v * z for v, (_, _, z) in zip(col, terms)) % q,
                            ((target >> t) & 1) * q // 2,
                        )
        self.assertEqual(
            [(t["truth"], t["same"], t["2"], t["single"]) for t in tot],
            [(4847, 4008, 8, 831), (4699, 4070, 2, 483)],
        )

    def test_order(self):
        data = read("union")
        dag = data["dag"]
        self.assertEqual((len(dag["nodes"]), dag["natural"], len(dag["values"])), (591, 774, 201))
        for r, start in zip(data["panels"], dag["roots"], strict=True):
            for m in range(256):
                j = start
                while j >= 0:
                    i, a, b = dag["nodes"][j]
                    j = b if (m >> i) & 1 else a
                v = 0 if m & r["neutral"] else sum(d for k, d in r["terms"] if m & k == k)
                self.assertEqual(dag["values"][-j - 1], v)

    def test_wire_bounds(self):
        v = read("wires")
        profiles = wires.profiles()
        self.assertEqual(len(v["shapes"]), 44)
        self.assertEqual(sum(r["uniform_guaranteed"] for r in v["shapes"]), 19)
        for p in v["shapes"]:
            m, r = p["m"], p["r"]
            self.assertEqual(p["two"][1]["record"], (m * m + 2 * r - 2) // (2 * r - 1))
            self.assertEqual(p["two"][2]["record"], 1 + (m != r))
        for row in v["schedules"]:
            m, r = row["m"], row["r"]
            h = profiles[m, r]
            # Replay in Newton coordinates rather than monomials.
            g = [
                [
                    comb(a - 1, i) * comb(d - 1, j)
                    for i, j in product(range(6), repeat=2)
                    if i + j <= 6
                ]
                for a, d in wires.points(h)
            ]
            blocks = defaultdict(list)
            for tag, (x, y) in zip(row["colours"], product(g, repeat=2), strict=True):
                blocks[tag].append(x + y[1:])
            self.assertEqual(len(blocks), wires.one(m, r, 2))
            for z in blocks.values():
                self.assertEqual(wires.modular_rank(z, 7), len(z))

    def test_box(self):
        p = read("fox")
        k = read("fox", XIV)["two"]
        t = list(map(Q, p["centre"]))
        b = p["box"]
        self.assertEqual(fox.certify(t, k, Q(b["radius"])), b)
        self.assertLess(Q(b["norm"]), 1624)
        self.assertLess(Q(b["residual"]), Q(1, 10**24))
        self.assertEqual(list(fox.prev.x.evaluate(p["extra"], k)), [0, 0, 0, 36])

        # Effects on the product value and on the two observations.
        def val(u):
            return sum((i + 1) * v for i, v in enumerate(u))

        diff = val(t[:5]) * val(t[5:10]) - val(t[10:15]) * val(t[15:20])
        self.assertLess(abs(diff + 6), Q(1, 10**17))

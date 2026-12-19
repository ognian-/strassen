"""Independent checks for the extended Campaign XX panels."""

import json
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from math import comb
from random import Random
from unittest import TestCase

from composition.campaign19 import ARCHIVE as XIX
from composition.campaign20 import ARCHIVE, PANELS, render
from composition.eight.matrix import encode
from composition.nineteen import transport
from composition.seventeen import digits
from composition.twenty import (
    chiral,
    comparisons,
    compiler,
    fox,
    matrix,
    rdic,
    trees,
    union,
    variations,
    walsh,
    wires,
)
from test_composition19 import rank


def read(name, root=ARCHIVE):
    return json.loads((root / (name + ".json")).read_text())


class Panels(TestCase):
    def test_records(self):
        for k in PANELS:
            self.assertEqual(json.loads(render(read(k))), read(k))
            self.assertGreater(read(k + "-seconds")["total"], 0)

    def test_programs(self):
        data = read("compiler")
        a = compiler.a.prev
        for r in [data["example"], *data["programs"]]:
            self.assertEqual(r["adds"] + r["products"], len(r["ops"]))
            for i, j in product(range(9), repeat=2):
                out = a.execute(r, a.a.UNIT[i], a.a.UNIT[j])
                self.assertEqual(
                    out,
                    [
                        int(i % 3 == j // 3 and 3 * (i // 3) + j % 3 == k)
                        for k in a.indices(r["mask"])
                    ],
                )

    def test_alphabet(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as d:
            exe = compiler.build(d, "compiler", Path(compiler.__file__).parent)
            for n in (3, 4, 5, 6):
                rows = tuple(
                    tuple(int(i < k) for i in range(9)) for k in range(2, n + 1) if k != n - 1
                )
                # Prefix chain missing one parent. Search against a
                # deliberately loose incumbent and compare full closure.
                _, r = compiler.improve(exe, rows, dict(cost=len(rows) + 2))
                self.assertEqual(
                    r["cost"], len(compiler.a.price(rows + compiler.a.prev.a.UNIT)["gates"])
                )

    def test_transport(self):
        b = transport.b
        data = read("transport", b.TEN)
        for k, r in read("transport").items():
            if not r["graphs"]:
                continue
            _, spaces, h = b.data(data[k])
            self.assertEqual(r["sections"], sum(len(q) for i, m, q in r["graphs"]))
            for ids, m, choices in r["graphs"]:
                count = sum(i in ids and j in ids for i, j in h)
                self.assertEqual(count - m.bit_count(), len(ids) - 4)
                self.assertTrue(all(v[0] >= 0 for v in choices))
            self.assertEqual(len(set((tuple(i), m) for i, m, q in r["graphs"])), 17001)

    def test_population(self):
        data = read("population")
        before = read("population", XIX)
        panel = read("matrix")
        sizes = Counter()
        for k, h in matrix.variants():
            terms = [list(map(int, x.split())) for x in encode(h).splitlines()]
            self.assertEqual(sum(r["count"] for r in data[k].values()), comb(23, 15))
            tags = {}
            for tag, b in data[k].items():
                n = b["count"] - b["rejected"]
                self.assertEqual(b["sample"][:64], before[k][tag]["sample"])
                self.assertEqual(len(b["sample"]), n if tag[-1] == "8" else min(128, n))
                for m in b["sample"]:
                    self.assertEqual(m.bit_count(), 15)
                    r = sorted(
                        rank(v for i, v in enumerate(col) if m >> i & 1) for col in zip(*terms)
                    )
                    self.assertEqual(tag, "".join(map(str, r)))
                    tags[m] = tag
            self.assertEqual(list(tags), [v[0] for v in panel[k]])
            for v in panel[k]:
                self.assertEqual(len(v), 18)
                t = tags[v[0]][-1]
                sizes[t] += 1
                self.assertLessEqual(v[2] - v[13], 12 if t == "8" else 96)
                if t == "8":
                    self.assertGreater(v[10], 0)
        self.assertEqual(sizes, {"8": 2641, "9": 7885})

    def test_mixed(self):
        r = read("walsh")
        a, b = walsh.replay(walsh.a.x.library())
        self.assertEqual([a["price"], b["price"]], [56, 56])
        self.assertEqual([list(z) for z in b["ops"]], r["example"]["ops"])
        self.assertEqual([min(28, c) for c, n in r["scores"]], [28, 27, 28, 28, 28, 28, 26, 28])

    def test_targets(self):
        for case, r in zip(trees.cases(), read("trees")["records"], strict=True):
            h, x, y, t = case
            self.assertEqual([h, x, y], [r["shape"], r["x"], r["y"]])
            ok = {z for z in range(32768) if (x ^ z).bit_count() == 8 and (y ^ z).bit_count() == 8}
            self.assertEqual(ok, {trees.decode(x, y, j) for j in range(2450)})
            trees.a.verify(t, (x, y, r["third"]), r["edges"])
            self.assertFalse(r["common"])
        with self.assertRaises(ValueError):
            trees.decode(x, y, 2450)

    def test_rotations(self):
        r = read("rotations")
        self.assertEqual(len(r["records"]), 448)
        self.assertEqual(r["test"], list(map(sum, zip(*r["records"][112:]))))
        for changed, safe, skips, misses in r["records"]:
            self.assertLessEqual(changed + safe, 2450)
            self.assertLessEqual(misses, min(changed, skips))

    def test_streams(self):
        r = read("execution")
        self.assertEqual(r["chosen"], read("execution", XIX)["chosen"])
        self.assertEqual(r["score"], sum(a["prices"][5] for a in r["streams"]))
        prev = read("primes", XIX)
        for v in read("primes"):
            frozen = next(x for x in prev if x["degree"] == v["degree"] and x["start"] == 944)
            self.assertEqual(
                frozen["selected"]["union"]["constants"], v["selected"]["frozen"]["constants"]
            )
            self.assertLessEqual(max(z["hits"] for z in v["selected"].values()), v["oracle"])


class Arithmetic(TestCase):
    def test_five(self):
        r = read("digits")
        self.assertEqual(r["cases"], comb(428, 5))
        self.assertEqual(
            sum(row[2] for row in r["transitions"]) + r["repeated_class_weight"],
            comb(r["limit"] - 1, 5),
        )
        for loops, f in digits.controls():

            def arrival(extras):
                rows = [x for b in (*digits.u.BASES, *extras) for x in digits.u.observe(loops, b)]
                for i, vs in enumerate(digits.u.flags(digits.u.reduce_flags(rows)), 1):
                    if rank(vs) == rank([*vs, f]):
                        return i
                return 4

            for i, j, n, *bs in r["transitions"]:
                if i > j:
                    self.assertEqual(arrival(bs), j)
                    self.assertEqual(min(map(arrival, combinations(bs, 4))), i)

    def test_reflection(self):
        for n in (2, 3, 4):
            for v in product(range(8), repeat=n):
                self.assertEqual(rdic.decode(rdic.encode(v), n), v)
        a, b = (0, 0), (4, 4)
        self.assertEqual(rdic.encode(a)[:2], rdic.encode(b)[:2])
        self.assertNotEqual(rdic.encode(a), rdic.encode(b))
        r = read("rdic")
        loops = next(c["loops"] for c in rdic.u.charts() if c["centre"] == r["centre"])
        for d in r["records"]:
            for i, ex in enumerate(d["examples"], 1):
                for key, (mask, drops) in ex.items():
                    rows = [
                        v
                        for b in [*[rdic.u.BASES[j] for j in rdic.indices(mask)], 48]
                        for k, v in enumerate(rdic.u.observe(loops, b))
                        if [b, k] not in drops
                    ]
                    joint = rdic.u.flags(rdic.u.reduce_flags(rows))[i]
                    self.assertEqual(rank(joint) == rank([*joint, 20]), key != "lost")

    def test_panels(self):
        r = read("union")
        self.assertEqual(
            [r["counts"][k] for k in ("insert", "clear")],
            read("fold_pilot")["unions"]["totals"][1:],
        )
        rng = Random(20)
        for _ in range(10):
            table = [rng.randrange(3) for _ in range(16)] * 16
            ks, active, step, out = union.tables(table)
            self.assertLess(active, 16)
            self.assertEqual(
                len(step), len({tuple(table[m | h] for h in range(256)) for m in range(256)})
            )

    def test_scalars(self):
        t, r, h, _ = fox.f.clock_rows(6)
        for row in read("fox")["scalars"]:
            p = row["proof"]
            R = fox.independent(h[:16] + [fox.f.x.evaluate(row["weights"], list(zip(*h[16:21])))])
            y = list(map(Q, p["centre"]))
            v, j = fox.f.equations(y, t, R)
            c, inv = fox.f.inverse(j, p["columns"])
            beta = max(map(abs, fox.f.x.evaluate(v, inv)))
            norm = max(sum(map(abs, w)) for w in inv)
            L = 4 * max(sum(map(abs, w)) for w in R)
            d = Q(p["radius"])
            self.assertLess(beta + norm * L * d * d, d)
            self.assertLess(2 * norm * L * d, 1)
            self.assertGreater(min(y), d)
            self.assertGreater((y[12] - d) * (y[18] - d), (y[0] + d) * (y[6] + d))

    def test_seven(self):
        s = fox.seven()
        self.assertEqual(s, read("fox")["seven"])
        self.assertEqual(len(s["lifted"]), comb(s["dimension"] + 4, 5))
        self.assertEqual(s["gradient"], [2, 0])

    def test_pencil(self):
        v = read("pencil")
        self.assertEqual(v["modular"] + len(v["exceptions"]), comb(v["primitive"], 2))
        t, r, h, _ = fox.f.clock_rows(6)
        for i, j, r in v["exceptions"]:

            def image(n):
                y = [n // 6**k % 6 for k in range(6)]
                return [
                    [
                        sum(
                            a * (y[b - 1] * (c == k) + y[c - 1] * (b == k and b != c))
                            for (b, c), a in zip(t, row)
                        )
                        for k in range(1, 7)
                    ]
                    for row in h[:16]
                ]

            self.assertEqual(fox.f.rank([x + y for x, y in zip(image(i), image(j))]), 11)

    def test_layers(self):
        r = read("wires")
        for n, c in r["records"]:
            self.assertEqual(c, comb(n + 32, n - 2))
        for c, h in r["fixed"]:
            self.assertGreaterEqual((h - 1) ** 2, c - h)
        for a, b, score, v, k, x, y in r["future"]["examples"][1:]:
            for pair, cost in [(a, x), (b, y)]:
                p = wires.w.multiply(*[wires.w.coeff(*t, 1) for t in pair])

                def price(z, k):
                    return (sum(z) - 1) // sum(z[: k + 1]) + 1

                self.assertEqual([price(p, i) for i in range(len(score))], score)
                self.assertEqual(price(wires.w.multiply(p, wires.w.coeff(*v, 1)), k), cost)


class Planning(TestCase):
    def test_jones(self):
        r = read("variations")
        rows = {f: tuple(q) for f, *q in r["new"]}
        self.assertEqual(len(rows), 771)
        for f, q in rows.items():
            self.assertEqual(f, variations.mask(q))
            self.assertFalse(f & 1048)
            self.assertNotEqual(f & 4128, 4128)
            self.assertGreaterEqual(min(q), 0)
        for s in r["prices"].values():
            self.assertEqual(s["baseline"][0], 3248)
            self.assertLessEqual(s["rank"], r["upper"])
            self.assertGreaterEqual(s["rank"], s["first"][0])
            self.assertEqual(s["lower"], 89088 + s["rank"])

    def test_incremental(self):
        # Compare actual signed prices of every permutation, including
        # disappearance of supports, fresh labels and base-only changes.
        rng = Random(201)
        planner = comparisons.Planner(6)
        charges = {}
        for i in range(40):
            for _ in range(5):
                t = rng.randrange(1, 64)
                k = 16 * t + rng.choice(list(comparisons.indices(t)))
                charges[k] = rng.randrange(-3, 4)
            if i % 5 == 4:
                charges.clear()
            got, _ = planner.solve(i, charges)

            def price(order):
                total = i
                rest = 63
                for j in order:
                    total += sum(
                        v for k, v in charges.items() if k % 16 == j and not (k // 16) & ~rest
                    )
                    rest ^= 1 << j
                return total

            out = [(price(order), order) for order in permutations(range(6))]
            best, order = min(out)
            self.assertEqual(
                got, dict(cost=best, order=list(order), ties=sum(v == best for v, _ in out))
            )

    def test_updates(self):
        v = [c for r in read("folds") for c in r["updates"]]
        self.assertEqual(len(v), 54)
        self.assertGreater(sum(c["owners"] for c in v), 0)
        self.assertTrue(all(c["new"] <= c["rebuild"] for c in v))
        self.assertEqual(len(read("comparisons")), 26)

    def test_probes(self):
        # For every missing probe, choose three consecutive digits
        # whose top two avoid it. Equal readings split on that label.
        for m in range(5, 11):
            for e in range(m):
                h = next(h for h in range(m - 2) if e not in (h + 1, h + 2))
                a = ((1 << m) - 1 - (1 << e), h + 2, h + 1)
                b = ((1 << m) - 1, h + 2, h)
                for s in [0, *[1 << i for i in range(m)]]:
                    self.assertEqual(chiral.read(m, a, s) == chiral.read(m, b, s), s != 1 << e)

    def test_cancellation(self):
        a, b = (6, 1, 2), (7, 0, 2)
        self.assertEqual(chiral.read(4, a), chiral.read(4, b))
        self.assertNotEqual(chiral.read(4, a, 1), chiral.read(4, b, 1))
        self.assertEqual(chiral.read(4, chiral.attach(a, 0, True)), -chiral.read(4, a, 1))


class CrossChecks(TestCase):
    def test_quintuple_screen(self):
        from math import prod
        from pathlib import Path
        from subprocess import check_output
        from tempfile import TemporaryDirectory

        from composition.nine.matrix import build

        # A small weighted instance. Include all three arrival levels,
        # shortcuts, and a target requiring all five unit directions.
        target = 31
        rows = [
            tuple((1 << j if i == k else 0) for i in range(21)) for j in range(3) for k in range(5)
        ]
        rows += [tuple((3, 1, 1, 1, 1)[i] if i < 5 else 0 for i in range(21))]

        def arrival(ids):
            return digits.arrival([rows[j] for j in ids], target)

        data = [f"{len(rows)} {target}"]
        data += [" ".join(map(str, [j + 1, j + 1, 1, *v])) for j, v in enumerate(rows)]
        data += ["".join(str(arrival([i, j])) for j in range(len(rows))) for i in range(len(rows))]
        with TemporaryDirectory() as d:
            exe = build(d, "digits", Path(ARCHIVE).parents[1] / "composition/twenty")
            lines = check_output([exe], input="\n".join(data) + "\n", text=True).splitlines()
        total = Counter()
        survivors = 0
        prices = {q: arrival(q) for q in combinations(range(len(rows)), 4)}
        for q in combinations(range(len(rows)), 5):
            best = min(prices[u] for u in combinations(q, 4))
            if best > 1:
                survivors += 1
                total[best, arrival(q)] += prod(i + 1 for i in q)
        self.assertEqual(int(lines[0].split()[0]), survivors)
        self.assertGreater(total[4, 1], 0)
        for line in lines[1:]:
            i, j, n, *_ = map(int, line.split())
            self.assertEqual(total[i, j], n)

    def test_unequal_ideals(self):
        w = wires.w
        data = read("wires")
        choices = [(18, 17, 9), *data["menus"]]
        for t1, t2 in combinations(choices, 2):
            for fixed in [[], [(3, 3)], [(7, 7), (30, 24)]]:
                params = [(*a, 0, 1) for a in fixed] + [(*t1, 1), (*t2, 1)]
                for b in range(2 * len(params) + 1):
                    flow = w.mixed(params, b)
                    self.assertEqual(flow["box"], flow["price"])

    def test_old_exclusions(self):
        def decisions(path):
            return {(k, q[0]) for k, r in read("matrix", path).items() for q in r if q[1]}

        old = decisions(XIX)
        new = decisions(ARCHIVE)
        self.assertTrue(old <= new)
        self.assertEqual(len(new - old), 1467)

    def test_independent_quintics(self):
        # Re-evaluate only the archived columns with the six-term
        # determinant formula at different points and another prime.
        from itertools import combinations_with_replacement as cwr

        cert = read("fox")["seven"]
        types, radicals, observations, _ = fox.f.clock_rows(7)
        kernel = fox.f.kernel(observations[: 3 * len(radicals)])
        minors = list(cwr(combinations(range(6), 3), 2))
        quadratics = list(cwr(range(6), 2))
        rng = Random(2020)
        piv = {}
        prime = 1013
        for _ in range(255):
            u = [rng.randrange(prime) for i in range(6)]
            a = [[0] * 7 for i in range(7)]
            for (i, j), c in zip(types, zip(*kernel), strict=True):
                x = sum(r * s for r, s in zip(u, c, strict=True))
                a[i - 1][j - 1] = a[j - 1][i - 1] = (1 + (i == j)) * x % prime
            cubics = []
            for idx in cert["columns"]:
                (i, j, k), (r, s, t) = minors[idx]
                d = a[i][r] * (a[j][s] * a[k][t] - a[j][t] * a[k][s])
                d += a[i][s] * (a[j][t] * a[k][r] - a[j][r] * a[k][t])
                d += a[i][t] * (a[j][r] * a[k][s] - a[j][s] * a[k][r])
                cubics.append(d % prime)
            v = []
            for idx in cert["lifted"]:
                q, c = divmod(idx, len(cubics))
                i, j = quadratics[q]
                v.append(cubics[c] * u[i] * u[j] % prime)
            for i, b in enumerate(v):
                if not b:
                    continue
                if i not in piv:
                    inv = pow(b, -1, prime)
                    piv[i] = [x * inv % prime for x in v[i:]]
                    break
                for j, y in enumerate(piv[i], i):
                    v[j] = (v[j] - b * y) % prime
        self.assertEqual(len(piv), 252)

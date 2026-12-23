"""Campaign XLVI. Check the archived witnesses without the external tree data."""

import json
import unittest
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import comb

from composition.campaign46 import ARCHIVE, PANELS, run
from composition.fortysix.common import get


def data(k):
    return get(k, ARCHIVE)


class Campaign46(unittest.TestCase):
    def test_records(self):
        self.assertEqual(len(PANELS), 50)
        for p in PANELS:
            self.assertTrue(data(p), p)
        for p in ("wires", "discount", "jets", "learning", "marks"):
            self.assertEqual(json.loads(json.dumps(run(p, {}))), data(p), p)

    def test_compiler(self):
        from composition.fortysix.compiler import c

        z = data("compiler")
        self.assertEqual(sum(bool(e) and v[-1] < 999 for _, e, v, _ in z["rows"]), 34)
        t = z["program"]
        c.replay(t, z["order"])
        ops = {j: {abs(a), abs(b)} for j, (_, a, b) in enumerate(t["ops"], 19)}
        self.assertEqual([r[:2] for r in z["bills"]], [[54, 9], [27, 8]])
        for cap, (bill, opening, masks) in zip((14, 15), z["bills"], strict=True):
            left = set(ops)
            prev = set()
            for gate, mask in zip([*z["order"], 0], masks, strict=True):
                used = set(map(abs, t["outputs"])).union(*(ops[j] for j in left))
                live = used - left
                absent = {i for i in range(mask.bit_length()) if mask >> i & 1}
                self.assertLessEqual(len(live), 17)
                self.assertTrue(absent <= live)
                self.assertEqual(len(absent), max(0, len(live) - cap))
                if gate:
                    self.assertTrue(ops[gate] <= live - absent)
                    left.remove(gate)
                bill -= len(absent)
                opening -= len(absent - prev)
                prev = absent
            self.assertEqual((bill, opening, left), (0, 0, set()))

    def test_modulus(self):
        z = data("residue")
        control = get("third")
        seen = set()
        misses = 0
        for j, exact, pair, counts in z["rows"]:
            self.assertEqual(exact[1:], pair[3:])
            misses += sum(x != y for x, y in zip(exact[1:], pair[:3]))
            self.assertTrue(counts[0] <= counts[2] and counts[1] <= counts[3])
            if j < len(control["cases"]):
                self.assertEqual(exact, control["records"][str(j)][2][-1])
            seen.add(j)
        self.assertEqual(len(seen), 1114 + 34)
        self.assertEqual(misses, 25)
        self.assertEqual(
            [r[2][3] for r in data("eml")["rows"]], [r[1] for r in data("eml")["rows"]]
        )

    def test_digits(self):
        n, _, _, cut, marker, *seq = data("digits")["rows"][-1]
        self.assertEqual((n, len(seq), cut), (12, 12, 1))
        seen = {}
        for j, w in enumerate(x for x in range(64) if x.bit_count() == 3):
            label = 1 - (w >> 5)
            self.assertEqual(marker >> j & 1, label)
            code = [w >> i & 1 for i in seq]
            code.insert(cut, label)
            for s in combinations(range(13), 11):
                u = tuple(code[i] for i in s)
                self.assertEqual(seen.setdefault(u, w), w)
        self.assertEqual(len(seen), 360)

    def test_signs(self):
        # One bit per signing. Count the negative contributions at each cell
        # by a Boolean convolution independent of the generator's elimination.
        @cache
        def table(n):
            all_bits = (1 << (1 << n)) - 1
            return all_bits, [
                all_bits // ((1 << (1 << j)) + 1) << (1 << j) for j in range(n)
            ]

        old = get("boxes4")
        target = set(old["singletons"] + old["corrections"])
        z = data("boxes")
        self.assertEqual(z["counts"], [[i, comb(64, i)] for i in range(4)])
        hist = Counter()
        by = defaultdict(Counter)
        for E, boxes, _ in z["solutions"]:
            n = sum(m.bit_count() for b in boxes for m in b) - 2 * len(boxes)
            all_bits, columns = table(n)
            seq = iter(columns)
            neg = defaultdict(list)
            for box in boxes:
                parts = []
                for axis, m in enumerate(box):
                    ids = [i for i in range(4) if m >> i & 1]
                    parts.append(
                        [
                            (i, 0 if not k and axis < 2 else next(seq))
                            for k, i in enumerate(ids)
                        ]
                    )
                for (i, u), (j, v), (k, w) in product(*parts):
                    neg[16 * i + 4 * j + k].append(u ^ v ^ w)
            self.assertEqual({i for i, r in neg.items() if len(r) % 2}, target ^ set(E))
            good = all_bits
            for i, cols in neg.items():
                if i in E:
                    continue
                bits = [all_bits]
                for x in cols:
                    bits = [(a & ~x) | (b & x) for a, b in zip(bits + [0], [0] + bits)]
                good &= bits[(len(cols) - int(i in target)) // 2]
            count = good.bit_count()
            hist[count] += 1
            by[tuple(E)][count] += 1
        self.assertEqual(
            sorted(hist.items()), [tuple(r) for r in data("signed")["hist"]]
        )
        self.assertEqual(sum(k * v for k, v in hist.items()), 39992)
        self.assertEqual(set(by), set(combinations(sorted(target), 3)))
        for E, (size, count, best) in data("signed")["by_support"]:
            counts = by[tuple(E)]
            self.assertEqual(
                [size, count, best[0]],
                [counts.total(), sum(k * v for k, v in counts.items()), 3],
            )

    def test_geometry(self):
        from composition.fortysix.geometry import box, chord, exclude, inside, square

        records = data("geometry")
        self.assertEqual([len(g) for _, g, _ in records], [80, 80, 61])
        for m, g, _ in records:
            for n, (i, j, t, w) in enumerate(g, 1):
                Q = square(m, n)
                if m == 16 and n >= 34:
                    Q[0], Q[1] = Q[1], Q[0]
                a, b, c, d = Q[i:] + Q[:i]
                if j is None:
                    v = inside(*map(box, (b, c, d, a)))
                else:
                    if t:
                        h = tuple(t) if isinstance(t, list) else (t, t)
                        self.assertGreater(inside(*map(box, (b, h, d, c))), 0)
                        c = h
                    v = chord((a, b, c, d), F(j, 16))
                self.assertEqual(v, F(w))
                self.assertGreater(v, 0)
        trace = exclude(square(16, 62))
        self.assertEqual(records[-1][-1], [[62, trace]])
        self.assertEqual(trace[-1], [16384, -1, 0])

    def test_fox(self):
        from composition.fortysix.fox import forms, ins, val

        r = data("fox")[-1]
        x, y = map(F, r["point"])
        f = list(forms(r["bank"], r["survivors"]))

        def det(rows):
            (a, b, c), (d, e, g), (h, i, j) = rows
            return a * (e * j - g * i) - b * (d * j - g * h) + c * (d * i - e * h)

        self.assertTrue(any(map(det, combinations(f[: len(ins.old.f.bank())], 3))))
        vals = [val(z, x, y) for z in f]
        ranked = sorted(map(abs, vals))
        self.assertEqual(ranked[-5] / ranked[-1], F(r["upper"]))
        self.assertEqual(r["upper"], r["price"])
        a, b, c, p, q = r["trip"]
        self.assertEqual([p * vals[b], q * vals[c]], [vals[a]] * 2)
        self.assertEqual(abs(vals[a]), ranked[-5])
        self.assertEqual(r["proof"][0], r["ties"][0])
        self.assertIsNone(r["proof"][3])
        self.assertEqual(r["proof"][4]["banks"], 104 * comb(6, 4))

        proofs = [r["proof"], *r["other_ties"]]
        self.assertTrue(all(u[3] is None for u in proofs))
        self.assertEqual([u[0] for u in proofs], r["ties"])
        self.assertEqual(
            r["ties"],
            [sorted([a, b, 15, 23, 29, 35]) for a, b in combinations([1, 3, 7, 9], 2)],
        )
        subsets = set(t for q in r["ties"] for t in combinations(q, 4))
        self.assertEqual(104 * len(subsets), r["verified_pairs"])
        self.assertEqual(sum(u[4]["banks"] for u in proofs), r["verified_pairs"])
        self.assertEqual(
            [u[:3] for u in r["upper_cover"]],
            [[4, 2328, 0], [3, 2328, 2090], [2, 238, 232]],
        )

    def test_truncation(self):
        z = data("rival")
        for (pairs, exceptions), count in zip(z["data"], [62, 71], strict=True):
            self.assertEqual(len(exceptions), count)
            comp = {}
            for (i, j, a, b), d in sorted(pairs, key=lambda p: p[1]):
                if d > 699052:
                    break
                u, v = (0, i, a), (1, j, b)
                p = comp.setdefault(u, u)
                q = comp.setdefault(v, v)
                comp = {k: p if t == q else t for k, t in comp.items()}
            self.assertEqual(len(set(comp.values())), 1)
            self.assertEqual(
                set(comp),
                {v for (i, j, a, b), d in pairs for v in [(0, i, a), (1, j, b)]},
            )
        self.assertEqual(
            [(h, n) for h, lo, hi, n in data("bounds")["classes"] if lo <= 0], [(7, 75)]
        )

    def test_obstructions(self):
        self.assertEqual(
            [
                k
                for _, (_, k, g, n) in data("transport")["failures"]
                if k == len(g) and n < 500
            ],
            [7, 25, 15, 7],
        )
        self.assertEqual(sum(bool(f) for *_, f in data("wires")), 7)
        self.assertEqual([r[4] for r in data("split")["totals"]], [0, 0])
        self.assertEqual(sum(r[1] for r in data("phase")["parts"]), 210)
        for n, rows in data("paths").items():
            self.assertEqual(len(rows), 12)
            self.assertTrue(
                all(
                    (x[0] >= 10**9) == (n == "two")
                    for _, _, a, b in rows
                    for x in (a, b)
                )
            )

    def test_higher_order_insertions(self):
        from composition.fortythree.harmonics import signals

        rows = data("harmonics")
        self.assertEqual(len(rows), 116)
        totals = Counter()
        for *_, layers in rows:
            for i, (_, n, _) in enumerate(layers):
                totals[i] += n
        self.assertEqual(+totals, {1: 1106, 2: 86, 3: 12})

        def replay(graph, code, split):
            for a, b, r, layers in rows:
                _, n, triples = layers[3]
                self.assertEqual(len(triples), n)
                for x in triples:
                    self.assertEqual(x.bit_count(), 3)
                    part = x
                    while True:
                        H = [[], []]
                        for t, i, j in graph:
                            k = (
                                (t & (r | part)).bit_count()
                                + int(a & t == a)
                                + int(b & t == b)
                            ) % 2
                            H[k].append((t, i, j))
                        self.assertEqual(
                            max(code(tuple(g))[0] for g in H) > 14, part == x
                        )
                        if part == 0:
                            break
                        part = (part - 1) & x

        signals(replay)

    def test_fees(self):
        x, y = data("exchange")
        self.assertEqual(y[3][-1][3], None)
        self.assertEqual([r[:3] for r in y[3][-2][4]], [[292, 576, 59], [292, 580, 58]])
        self.assertEqual(x[3][-1][3][:3], [22, 40, 56])
        self.assertEqual(data("dispatch")["core"], [[232, 4, False]])
        self.assertEqual(data("dispatch")["singles"], [[232, 4]])
        self.assertEqual(data("displacement")["best"][:2], [84, 77])
        self.assertEqual(
            {(common, stop): n for (common, stop), n, *_ in data("walsh")},
            {
                (False, "1/2"): 288,
                (True, "1"): 288,
                (False, "never"): 288,
                (True, "never"): 288,
            },
        )
        for i, k, a, b, train, test in data("incidence"):
            self.assertLessEqual((a ^ b).bit_count(), 1)
            self.assertLessEqual(train[1], train[2])
            self.assertLessEqual(train[3], train[1])
            self.assertEqual(test[1], test[2])
        for _, _, _, _, _, _, w in data("witness"):
            if w:
                self.assertFalse(w[0][1] & w[1][1])
                self.assertNotEqual(w[0][2], w[1][2])

"""Independent finite controls for LVII observation and delivery prices."""

from itertools import combinations, permutations, product
from unittest import TestCase

from gmpy2 import mpq as Q

from composition.fiftyseven.calibrations_packets import membership
from composition.fiftyseven.calibrations_pascal import alphabet, kernel, look
from composition.fiftyseven.calibrations_spares import ann
from composition.fiftyseven.calibrations_wires import replay
from composition.fiftysix.missbranch import spatial
from composition.fiftysix.sparebits import det
from composition.fiftysix.twoscales import EPS, onset
from composition.fiftythree._fox import bank, dot, unpack
from composition.fortyseven.common import past


def trees(l, r):
    if l + 1 == r:
        yield [l]
        return
    for p in range(l + 1, r):
        for x, y in product(trees(l, p), trees(p, r)):
            yield [p, x, y]


def prune(t, i, low):
    if len(t) == 1:
        return t if (t[0] < i if low else t[0] > i) else None
    p, x, y = t
    l, r = prune(x, i, low), prune(y, i, low)
    if l and r:
        return [p, l, r]
    return l or r


class Delivery(TestCase):
    def test_pruning(self):
        H = [11, 9, 13, 7, 10]
        Z = kernel(H, 3)
        self.assertEqual([[4 * a + 3 * b for a, b in row] for row in spatial(H)], Z)
        scores = []
        for t in trees(0, len(H)):
            v = [0, 0]
            for i, j in permutations(range(len(H)), 2):
                new = prune(t, i, j < i)
                probes = look(i, j, new, True)
                self.assertEqual(probes, look(i, j, t))
                v[j > i] += Z[i][j] * probes
            scores.append([sum(v), *v])
        self.assertEqual([u for u, t in alphabet(Z)], list(map(min, zip(*scores))))

    def test_weighted(self):
        weights = [19, 1, 4, 22, 10]
        for bits in product(range(2), repeat=5):
            best = 10**9
            for order in permutations(range(5)):
                live = set(order)
                fee = 0
                for j in order:
                    if len({bits[i] for i in live}) < 2:
                        break
                    fee += 4 + sum(weights[i] for i in live)
                    live.remove(j)
                best = min(best, fee)
            self.assertEqual(best, membership(weights, bits, 4)[0])
        for p in past(57, "calibrations_packets")["panels"]:
            d, _, _, _, fee, prev = p["packet"]
            x = p["minimum"]
            self.assertLess(fee, x)
            self.assertGreaterEqual(prev, x)
            self.assertTrue(
                all(
                    v[0] + 2 + (v[-1] + d - 2) // (d - 1) + (v[-2] + d - 2) // (d - 1)
                    >= x
                    for table in p["controls"]
                    for v in table[-1]
                )
            )

    def test_wires(self):
        U = past(57, "wirecycle")["projected"]
        for v in past(57, "calibrations_wires")["common"].values():
            W = v["addresses"]
            self.assertEqual(len(W), len(v["counts"]) - 1)
            for withdrawn, choices in v["completions"]:
                self.assertEqual(len(choices), 4)
                for m, p in choices:
                    self.assertEqual(m & p, p)
                    self.assertEqual(p.bit_count(), 14)
                    self.assertEqual(
                        [j for j in W if m >> U.index(j) & 1],
                        [j for j in W if j != withdrawn],
                    )

    def test_repeated(self):
        for w in ["110101" + "0" * 18, "0" * 34 + "1010", "00101" * 7]:
            counts = replay(w, 6)
            self.assertEqual(
                sum(v for (honest, invalid, failed), v in counts.items() if not failed),
                1,
            )
            self.assertGreater(counts[False, 1, True], 0)

    def test_markets(self):
        z = past(57, "calibrations_markets")
        signs = [z["jets"][25][i][1] for i in range(4)]
        self.assertEqual([R + L - H - S for H, R, L, S in signs], [-1, 0, 0, 1])
        self.assertTrue(
            all(Q(eta) <= Q(t) < Q(1, 4) for k, joint, t, eta, *_ in z["phase"])
        )
        h, m, u, v, b, p = z["dates"][1]
        self.assertEqual(next(i for i, t in enumerate(b) if t > p), 11)
        self.assertEqual(p, h * u + 2 * m)
        self.assertEqual(b[-1], h * v)

    def test_normals(self):
        bank0 = past(56, "sparebits")["banks"][0][0]
        systems = past(53, "normals")["systems"]
        for A in systems:
            for t in [bank0[:7], bank0[-7:], bank0[1:8]]:
                B = [A[i] for i in t]
                y = ann(B)
                for k in (0, 25, 31, 42):
                    self.assertEqual(
                        bool(det(B + [A[k]])), bool(sum(x * z for x, z in zip(A[k], y)))
                    )
        self.assertEqual(past(57, "calibrations_spares")["fronts"][0][-1][2], [0, 0])

    def test_clock(self):
        for row in past(57, "calibrations_clock")["experiments"]:
            for a, b, q, last in row["swallow"]["intervals"][::31]:
                self.assertLess(Q(a), Q(b))
                self.assertLessEqual(Q(b), onset(Q(q), EPS))
            for z in row["endpoints"]:
                for a, b in z["pairs"]:
                    x, y = Q(a), Q(b)
                    self.assertLess(x, y)
                    self.assertGreater(x.denominator + y.denominator, row["cap"])
                    self.assertEqual(
                        y.numerator * x.denominator - x.numerator * y.denominator, 1
                    )

    def test_loss(self):
        z = past(57, "calibrations_fox")
        q = Q(z["threshold"])
        ga, gb = map(Q, z["gains"])
        K, A, B = bank()
        for (f, g), cases in zip(
            [(ga, 1), (1, gb), (ga, gb)], z["active"], strict=True
        ):
            for mask, h, w in cases:
                p = list(map(int, w))
                majors = [abs(dot(u, p)) for u in K]
                self.assertEqual(sum(x >= q * max(majors) for x in majors), 4)
                old = set(unpack(B[h]))
                worst = 1
                for lost in combinations(set(z["plan"]) - {23}, 2):
                    live = set(z["plan"]) - set(lost)
                    prices = majors + [
                        abs(dot(A[i], p))
                        * (f if i == 23 else g if i == 35 and i in live else 1)
                        for i in live | old
                    ]
                    vals = sorted(prices, reverse=True)
                    worst = min(worst, Q(vals[4]) / vals[0])
                self.assertEqual(worst >= q, f != 1 and g != 1)
                if f == 1 or g == 1:
                    self.assertLessEqual(len(mask), 2)

    def test_traces(self):
        for b in past(57, "calibrations_poles").values():
            for n, m, fee, word, cover, live in b:
                self.assertEqual(n + m, sum(v[2] for v in live))
                self.assertEqual(len(word), fee)
                self.assertEqual(sum(bool(v[3]) for v in live), cover)

    def test_residual(self):
        z = past(57, "calibrations_flags")
        self.assertEqual(z["remaining"], 37)
        self.assertTrue(all(v[2][0] > 59049 for v in z["determinants"]))
        self.assertLess(z["determinants"][0][1][0], 59049)
        self.assertEqual(
            set(z["divisor_tests"]["au"]) | set(z["divisor_tests"]["ad"]),
            set(z["divisor_tests"]["adu"]),
        )

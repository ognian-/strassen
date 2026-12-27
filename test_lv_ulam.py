"""Independent short checks of the Ulam pilots and the archived evidence."""

import cmath
import json
import math
import unittest
from pathlib import Path

import mpmath as mp
import numpy as np
import sympy as sp

from composition.lv_pilot import interactions as ix
from composition.lv_pilot import move, scaled, sites, six, waveorders, waves

ROOT = Path(__file__).parent / "artifacts/campaign55_pilot"


def archive(name):
    return json.loads((ROOT / (name + ".json")).read_text())


class TestWaves(unittest.TestCase):
    def test_jumps(self):
        y, p = waves.arithmetic(600)
        self.assertEqual(p.tolist(), list(sp.primerange(2, 601)))
        expected = np.diff([math.log(math.lcm(*range(1, i + 1))) for i in range(601)])
        np.testing.assert_allclose(np.diff(y), expected, atol=2e-12)

    def test_contrasts(self):
        for r in (4, 13, 64, 101):
            W = waves.probes(r)
            waves.check_coordinates(r, W)
            t = np.arange(1, 8 * r + 1)
            np.testing.assert_allclose(W @ np.ones_like(t), 0, atol=1e-12)
            self.assertAlmostEqual(W[2] @ t, 0)
            self.assertGreater(abs(W[2] @ (t * t)), 1)
            self.assertLess(W[1] @ t, 0)
            odd, even, curve = W
            # Reflection fixes the corners. The final corner maps to itself.
            reflected = W[:, (-t - 1) % (8 * r)]
            np.testing.assert_allclose(reflected, [-odd, even, curve], atol=1e-14)

    def test_complex_formula(self):
        gamma = np.array(archive("waves")["gamma"], dtype=float)
        xs = np.arange(322.5, 340.0)

        def term(x):
            return (
                -2
                * sum(
                    cmath.exp(1j * g * math.log(x)) / (0.5 + 1j * g) for g in gamma[:32]
                ).real
            )

        linear = np.array([term(x) for x in xs])
        np.testing.assert_allclose(
            linear, dict(waves.models(np.log(xs), gamma))["zeros32"], atol=2e-13
        )
        raw = xs + np.sqrt(xs) * linear - 0.5 * np.log1p(-(xs**-2))
        np.testing.assert_allclose(
            sites.differences(np.log(xs), gamma)[1], np.diff(raw), atol=2e-11
        )

    def test_scores(self):
        panel = archive("waves")
        self.assertEqual(sum(b["sites"] for b in panel["bands"]), 16765056)
        for b in panel["bands"]:
            for c in b["centres"].values():
                line, mean, within = [c[k] for k in ("line", "ring_mean", "within")]
                self.assertAlmostEqual(
                    line["energy"], mean["energy"] + within["energy"], places=7
                )
                for j in (0, 1):
                    self.assertGreater(mean["score"][j], mean["score"][j + 2])
                    self.assertGreater(mean["score"][j], within["score"][j])
        self.assertLess(
            abs(archive("sites")["bands"][-1]["log_prime"]["site"]["score"][1]), 1e-6
        )


class TestSix(unittest.TestCase):
    def test_literal_positions(self):
        P = six.primes(24000)
        for k in range(1, 25):
            for c in (1, 2):
                vec = six.marks(k, c, P)
                data = {
                    n: [0] * 64 for n in ("digit", "prime", "parity", "first_split")
                }
                for j in range(1, 4 * k + 1):
                    n = [(6 * k - 1) ** 2 + j + 4 * k * i + c - 1 for i in range(6)]

                    def mark(name, bits, data=data):
                        data[name][sum(2**i for i, x in enumerate(bits) if x)] += 1

                    mark("prime", map(sp.isprime, n))
                    mark("digit", [x & 4 for x in n])
                    for t in range(14):
                        if t == 2:
                            mark("parity", [x % 2 for x in n])
                        if len({x % 2 for x in n}) == 2:
                            mark("first_split", [x % 2 for x in n])
                            break
                        n = [(3 * x + 1) // 2 if x % 2 else x // 2 for x in n]
                for key, value in data.items():
                    self.assertEqual(vec[key].tolist(), value)

    def test_reflection_and_ambiguity(self):
        for b in archive("six")["bands"]:
            p, q = b["centres"].values()
            self.assertEqual(p["prime"], q["prime"])
            for h in p.values():
                self.assertEqual(
                    h["diameter_skew"], h["contrasts"][0] - h["contrasts"][3]
                )
        v = archive("six")["bands"][0]["centres"]["1"]["prime"]
        h = v["triples"]
        same = 0
        extra = 0
        for u in range(-max(h), max(h) + 1):
            for w in range(-max(h), max(h) + 1):
                k = [a + b * u + c * w for a, b, c in zip(h, ix.A, ix.Z, strict=True)]
                if min(k) >= 0:
                    same += 1
                    extra += int(u == 4 * w)
        self.assertEqual((same, extra), (82, 2))

    def test_radius_three(self):
        def population(j):
            t = tuple(i for i in range(6) if sp.isprime(25 + j + 4 * i))
            positions = [tuple(sorted((i + h) % 6 for i in t)) for h in range(6)]
            return [positions.count(tr) for tr in ix.TRIPLES]

        a, b = population(2), population(4)
        self.assertEqual(tuple(y - x for x, y in zip(a, b, strict=True)), ix.Z)
        for r in six.PAIRS:
            self.assertEqual(ix.dot(a, r), ix.dot(b, r))
        for r in six.offsets():
            self.assertEqual([ix.dot(x, r) for x in (a, b)], [361, 361])
        self.assertEqual([ix.dot(x, ix.union_row("013")) for x in (a, b)], [6, 5])
        self.assertEqual(
            [ix.dot(x, ix.address_row(range(6))) for x in (a, b)], [58, 62]
        )

    def test_partial_motion(self):
        a, h, delta = sp.symbols("a h delta")
        pts = [a + h * i for i in range(6)]
        pts[5] += delta
        w = ix.address_row(pts)
        self.assertEqual(sp.expand(ix.dot(w, ix.Z)), 4 * h**3)
        self.assertEqual(sp.expand(ix.dot(w, ix.A)), -(h**3) - delta * h**2)

    def test_move(self):
        rows = archive("move")["panels"]
        for rec in rows:
            step = rec["last"]
            J = move.columns([i % 3 for i in [0, 4, 8, 12, 16, step]])
            self.assertEqual(J, rec["allowed"])
            mat = sp.Matrix(six.PAIRS)[:, J]
            if step == 18:
                self.assertEqual(mat.rank(), 14)
                v = mat.gauss_jordan_solve(sp.Matrix(rec["pairs"]))[0]
                self.assertEqual(list(v), [rec["triples"][i] for i in J])
            else:
                self.assertEqual(mat.rank(), 11)

    def test_orders_by_triples(self):
        for s in (2, 8):
            rows = []
            for j in range(3, 10):
                H = []
                for tr in ix.TRIPLES:
                    poly = np.array([1], dtype=object)
                    for i in tr:
                        poly = np.convolve(
                            poly,
                            [math.comb(s, k) * (2 * i - 5) ** k for k in range(s + 1)],
                        )
                    H.append(poly[j] if j < len(poly) else 0)
                v = [ix.dot(g, H) for g in six.SIGNED]
                self.assertEqual(
                    v, [a.subs(waveorders.s, s) for a in waveorders.row(j)]
                )
                rows.append(v)
            self.assertEqual(sp.Matrix(rows).rank(), 3 if s == 2 else 5)

    def test_asymptotic(self):
        with mp.workdps(100):
            for d, key in [
                (scaled.SHIFTED, "shifted_determinant"),
                (scaled.D, "uniform_minor"),
            ]:
                size = 5 if d == scaled.SHIFTED else 4
                x = mp.exp(mp.pi * 1j / 8)
                val = mp.matrix(
                    [
                        [
                            sum(
                                v * mp.power(x, t * sum(d[i] for i in tr))
                                for v, tr in zip(row, ix.TRIPLES, strict=True)
                            )
                            for row in six.SIGNED
                        ]
                        for t in range(1, 1 + size)
                    ]
                )
                if size == 4:
                    val = mp.matrix(
                        [[row[i] for i in (0, 1, 3, 4)] for row in val.tolist()]
                    )
                result = mp.det(val)
                exact = sp.Poly(archive("scaled")[key], sp.Symbol("x"))
                test = mp.polyval([int(u) for u in exact.all_coeffs()], x)
                self.assertLess(abs(result - test), mp.mpf("1e-70"))
            # Directly check the leading determinant, distinct exponents.
            e = mp.mpf("1e-5")
            z = [mp.mpc(0, i) for i in range(1, 6)]
            a = mp.matrix([waveorders.response(e, t) for t in z])
            factor = mp.fprod(t**3 for t in z) * mp.fprod(
                v * v - u * u for i, v in enumerate(z) for u in z[:i]
            )
            ratio = mp.det(a) / e**36 / factor / (-(mp.mpf(2) ** 35) / 105)
            self.assertLess(abs(ratio - 1), mp.mpf("1e-6"))


if __name__ == "__main__":
    unittest.main()

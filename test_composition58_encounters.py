"""Separate exact checks on the encounter bounds and their interpretation."""

import json
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from unittest import TestCase

from composition.fiftyeight import encounters as e

RECORD = json.loads(
    (Path(__file__).parent / "artifacts/campaign58/encounters.json").read_text()
)


class Encounters(TestCase):
    def test_transition(self):
        data = RECORD["late_root"]
        a, boundary, power = (
            Q(data[n]) for n in ("a", "radial_threshold", "u3_duration_power")
        )
        # Density loss after removing scales up to X^{-a} equals the stage
        # power at the threshold. The connection has strictly more slack.
        stage, conn = e.margin(5)
        self.assertEqual((5 - boundary) * a, stage)
        self.assertLess(stage, conn)
        self.assertEqual(1 - e.H, a * boundary)
        self.assertEqual(power, e.H + 3 * a)
        self.assertEqual(power, 6 * e.B * (1 - e.H) - 2 * a)
        self.assertLess(power, 1)
        self.assertEqual(2 * power, Q(data["u3_accuracy_power"]))
        self.assertTrue(3 < boundary < Q(49, 10) < e.CRITICAL)
        for t, reading in data["pressure"].items():
            self.assertEqual(Q(reading), (5 - Q(t)) * a - stage)
        # Direct floor n: X/(D+16R) lies strictly between half X/D and X/D.
        dy = data["dyadic"]
        log_s = dy["log2_duration"]
        self.assertEqual(dy["log2_trials"], 3 * a * log_s + 2)
        self.assertEqual(dy["log2_children_floor"], (1 - e.H) * log_s - 1)
        self.assertLess(dy["log2_trials"], dy["log2_children_floor"])
        self.assertLess(dy["log2_grid_per_child_floor"], dy["log2_D"])

    def test_terminal_core(self):
        # The grid is public. Repeated radii remove independence of the trials,
        # even though resampling a direction reproduces the one-query law.
        r = Q(1, 2)
        F = r**3
        H = (5 * r**3 - 3 * r**5) / 2
        n = 8
        self.assertGreater(1 - (1 - F) ** n, Q(1, 2))
        self.assertLess(H, Q(1, 2))
        # One shared T gives some hit only if T is small or a ball draw
        # lands sufficiently centrally. Bound by a radius split.
        for k in (3, 5, 7):
            r = Q(1, 2 ** (5 * k))
            n = 1 / r**3
            split = Q(1, 2**k)
            self.assertLess(split**3 + n * (r / split) ** 5, Q(1, 2))
        # Direct upper bound on the distance to the nearest point of each grid,
        # with a last partial cell shortened at the boundary.
        for w in (16, 20, 24):
            for length in (32, 33, 65):
                points = (*range(0, length, w // 4), length)
                miss = max(
                    min(abs(Q(j, 2) - p) for p in points) for j in range(2 * length + 1)
                )
                self.assertLess(6 * miss**2 + Q(w * w, 400), w * w)

    def test_disclosure(self):
        r = RECORD["late_root"]
        k = Q(r["address_growth"])
        a = Q(r["a"])
        self.assertEqual(k / 5, a / 2)
        self.assertEqual(e.H + k, 6 * e.B * (1 - e.H) - k)
        self.assertEqual(e.H + k, Q(r["selected_address_power"]))
        self.assertLess(k, 1 - e.H)
        # Disclosure of a threshold hit exploits just one selected index.
        for n in range(2, 20):
            self.assertLess((1 - Q(1, n)) ** n, Q(1, 2))
        # At time t_i-W the centre is fixed and its derivative is zero.
        # Test the nonlinear join, the cutoff point, and the inactive part.
        for d in (Q(1, 20), Q(1, 5), Q(1, 2), Q(19, 20), Q(1), Q(2)):
            x = max(0, 1 - d)
            for scale in (Q(10), Q(100), Q(1000)):
                dpi = scale * 30 * x**2 * (1 - x) ** 2
                for ratio in (Q(1, 10), Q(1, 2), Q(1)) if d < 1 else (Q(1),):
                    u = ratio**2 * (3 - 2 * ratio)
                    self.assertEqual(-1 + u * (2 - dpi) < 1, d < 1)

    def test_price(self):
        cost = RECORD["recursive"]
        r, u, p, k, c = (
            Q(cost[name])
            for name in ("duration", "tail", "radius", "attempts", "trial_grid")
        )
        self.assertEqual(Q(cost["accuracy"]), Q(58113, 32921))
        self.assertEqual(2 * r, Q(cost["accuracy"]))
        self.assertEqual(k, u * p)
        self.assertEqual(k + c, r)
        self.assertEqual(c, e.H * r)
        self.assertEqual(c, 6 * e.B * (1 - e.H) - 5 * p)
        self.assertLess(r, Q(RECORD["late_root"]["u3_duration_power"]))

    def test_inverse_witnesses(self):
        # Rational shell points with Pythagorean radial coordinates.
        def chi(x):
            return 10 * x**3 - 15 * x**4 + 6 * x**5

        for p in (Q(1, 10), Q(1, 2), Q(9, 10)):
            d = Q(10001, 100)
            length = Q(9999, 100)
            self.assertEqual(d**2 - length**2, 4)
            width = d / (2 - p)
            self.assertLess(width, d)
            self.assertLess(d, 2 * width)
            for sign in (-1, 1):
                z, center = Q(19), Q(19) + sign * length
                residual = chi(2 - d / width)
                radial = 30 * p**2 * (1 - p) ** 2 * (center - z) / (width * d)
                self.assertEqual(residual, chi(p))
                self.assertTrue(0 < residual < 1)
                self.assertGreater((center - z) * radial, 0)
        # Exact recovered coordinates after a probe less than 1/100
        # past departure. The unobserved scalar direction is variable.
        for sign, gap in product((-1, 1), (Q(1, 101), Q(1, 499), Q(1, 1000))):
            L = Q(1000)
            w = Q(20)
            H = L - gap
            theta = gap * chi(gap / w)
            y = (sign * L, Q(543))
            offset = [c * theta / L for c in y]
            Z = 1 + sum(c * c for c in offset)
            A = Q(500)
            v = 3 * (1 - Z / A) ** 2
            well = (A - Z) ** 3 / A**2
            corrected = [-2 * v * c for c in offset]
            self.assertTrue(0 < well < A)
            self.assertEqual(A**2 * well, (A - Z) ** 3)
            center = [-c / (2 * v) for c in corrected]
            distance = abs(center[0])
            self.assertEqual(distance, theta)
            self.assertEqual((H + gap), L)
            self.assertEqual(tuple(c * (H + gap) / distance for c in center), y)

    def test_two_transitions(self):
        data = RECORD["transitions"]
        gamma = e.B * (1 - e.H)
        u0 = Q(data["grid_endpoint"])
        u1 = Q(RECORD["late_root"]["radial_threshold"])
        self.assertEqual(Q(data["atom"]), gamma)
        self.assertEqual(e.H * (1 + u0), 1)
        self.assertEqual(Q(data["grid_endpoint_power"]), gamma / e.H)
        self.assertEqual(Q(data["pure_critical_double_log_saving"]), Q(163, 4109))
        self.assertEqual(Q(data["positive_log_gain_multiplier"]), 5 / u1)
        for u in (u0 / 2, u0, 2 * u0, Q(3), u1):
            t = 6 * gamma * u / (5 * (1 - e.H) + u * e.H)
            a = t * (1 - e.H) / u
            self.assertEqual(a <= gamma, u >= u0)
            self.assertEqual(t <= 1, u <= u1)
        # A critical log correction pays exactly its changed local moment.
        for log_gain in (Q(1, 2), 1, 2):
            self.assertEqual(log_gain + log_gain * (5 - u1) / u1, 5 * log_gain / u1)

    def test_scales(self):
        for rec in RECORD["ancestor_controls"]:
            b, h, s = (Q(rec[tag]) for tag in ("b", "h", "s"))
            a, c = e.margin(s, b, h)
            # Directly add the powers in each charged product.
            self.assertEqual(-a, 1 + (b * h - b) * (1 + s))
            self.assertEqual(-c, h + Q(1, 2) - b + s * (Q(1, 2) - b * h))
            self.assertEqual(rec["decay"], str(min(a, c)))
            self.assertLess(h / 2, Q(1, 2))
            self.assertTrue(Q(1, 2) < b * h < b < h < 1)
            self.assertGreater(h * (b + Q(1, 2)), 1)
            self.assertLess(h / 2 - b * h, b * h - b)
            L = rec["log2_floor"]
            self.assertGreater(L * (b - b * h), 6)
            self.assertGreater(L * (h - b), 4)
            self.assertGreater(L * (1 - h), 1)
            self.assertGreater(L * min(a, c), 55 + rec["log2_K_bound"])
            for p in (min(a, c), h - b, 1 - h):
                self.assertGreater(L * p * (1 - h), 1)
        self.assertLess(2**6 * (2 * 20**6 + 1) * 2**19, 2**52)

    def test_threshold(self):
        s = Q(RECORD["stage_threshold"])
        self.assertEqual(e.margin(s)[0], 0)
        self.assertEqual(e.margin(Q(RECORD["connection_threshold"]))[1], 0)
        self.assertTrue(Q(49, 10) < s < Q(499, 100))
        self.assertGreater(e.margin(s)[1], 0)
        self.assertEqual(
            tuple(map(Q, RECORD["fixed"]["3"])), (Q(-3147, 9604), Q(-5665, 38416))
        )
        self.assertEqual(
            tuple(map(Q, RECORD["fixed"]["499/100"])),
            (Q(26143, 3841600), Q(332781, 3841600)),
        )
        self.assertEqual(
            sum(e.H**k for k in range(12)),
            Q(RECORD["critical_log_sum_factor"]) * (1 - e.H**12),
        )

    def test_cylinders(self):
        cert = RECORD["cantor"]
        lo, hi = map(Q, cert["contraction"])
        self.assertTrue(Q(49, 100) < lo < hi < Q(1, 2))
        self.assertLess(lo**99, Q(1, 2**100))
        self.assertGreater(hi**99, Q(1, 2**100))
        # Unevaluated later digits range over a full normalized unit interval.
        # Direct address sums give independent enclosures on every cylinder.
        n = cert["depth"]
        words = list(product(range(2), repeat=n))
        a = [sum(d * lo**i * (1 - hi) for i, d in enumerate(word)) for word in words]
        b = [
            hi**n + sum(d * hi**i * (1 - lo) for i, d in enumerate(word))
            for word in words
        ]
        self.assertTrue(all(b[i] < a[i + 1] for i in range(len(a) - 1)))
        self.assertGreater(Q(cert["minimum_gap_lower_bound"]), 0)
        # Exclude every longer run even for the relaxed enclosures.
        for k, r, cap in cert["intervals"]:
            width = Q(999, 1000) * lo**k
            self.assertLessEqual(r, cap)
            self.assertTrue(all(a[i + r] - b[i] > width for i in range(len(a) - r)))
            self.assertTrue(
                any(
                    b[i + r - 1] - hi**n - (a[i] + hi**n) < width
                    for i in range(len(a) - r + 1)
                )
            )

    def test_cutoff_coupling(self):
        data = RECORD["reuse"]
        r, nu = Q(data["cutoff"]), Q(data["label_growth"])
        a, b = e.margin(5)
        self.assertTrue(0 < nu < 3 * r)
        self.assertEqual(
            list(map(Q, data["powers"])), [a - 5 * r, b - 5 * r, 3 * r - nu]
        )
        self.assertGreater(1 - e.H, 3 * min(a, b) / 5)
        # A radius can be public and still satisfy this law on a good stratum.
        # But its unconditional concentration cannot be used after disclosure.
        low, high = Q(1, 4), Q(1)
        t = low
        q = [min(Q(1), (t / y) ** 5) for y in (low, high)]
        p = sum(q) / 2
        self.assertTrue(p < q[0])
        self.assertEqual(sum(x * x for x in q) / 2 - p * p, (q[0] - q[1]) ** 2 / 4)
        self.assertGreater(sum(x * x for x in q) / 2, p * p)

    def test_segment_and_atom(self):
        # Flattening a hidden coordinate to mesh one preserves interval
        # estimates at physical radius >=1, never at arbitrary smaller radii.
        for sigma in (4, 16):
            p = Q(1, sigma)
            self.assertGreater(p, 2 * (p / 8) / sigma)
            for x in range(2 * sigma):
                for r in (1, 2):
                    cnt = sum(abs(v - x) <= r for v in range(sigma, 2 * sigma))
                    self.assertLessEqual(cnt, 2 * (r + 1))
        # In a physical outgoing gap the connector computes the *next*
        # signed endpoint from a first-coordinate distance and its remainder.
        for sign, t, z in product((-1, 1), [Q(i, 40) for i in range(41)], (-4, 4)):
            x = sign * 100
            y = sign * 13
            center = (1 - t) * y + t * x
            rem = (1 - t) * abs(x - y)
            self.assertEqual(abs(x - (center + z) - sign * rem), abs(z))
            self.assertLessEqual(4 / max(1 - t, t), 8)

    def test_cost_of_conditioning(self):
        # Only the last seed-independent choice reaches the target pointer.
        # The candidate is defined on all four outcomes, including misses.
        rows = [(k == 3, k == 3) for k in range(4)]
        self.assertEqual(Q(sum(hit for reached, hit in rows), len(rows)), Q(1, 4))
        self.assertEqual(
            Q(
                sum(hit for reached, hit in rows if reached),
                sum(reached for reached, hit in rows),
            ),
            1,
        )

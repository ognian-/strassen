"""Independent arithmetic and geometry checks for the degree-33 return experiments."""

import json
from itertools import product
from math import comb, factorial, prod
from pathlib import Path
from unittest import TestCase

from composition.sixtyfour import scroll
from composition.sixtyone.traces import counts, terms

HERE = Path(__file__).parent / "artifacts/campaign64"


class Trinomials(TestCase):
    def test_silent_branch(self):
        support = [[0, 2, 22, 13, 0, 0], [15, 11, 1, 7, 3, 0], [5, 5, 4, 0, 1, 22]]
        for order in range(1, 5):
            direct = {}
            for c in product(range(order + 1), repeat=3):
                if sum(c) != order:
                    continue
                for t, v in scroll.V.items():
                    r = tuple(
                        b + sum(i * j for i, j in zip(c, s, strict=True))
                        for b, s in zip(v, zip(*support, strict=True), strict=True)
                    )
                    shift = [k // 33 for k in r]
                    if sum(shift) >= order:
                        continue
                    shift[0] += order - 1 - sum(shift)
                    h = tuple(32 + 33 * l - b for l, b in zip(shift, r, strict=True))
                    self.assertTrue(min(h) >= 0 and sum(h) == 60 - 4 * order)
                    m = factorial(order) // prod(factorial(i) for i in c)
                    for j, k in zip(v, shift, strict=True):
                        for l in range(1, k + 1):
                            m *= 33 * l - j
                    direct.setdefault(h, []).append((c, t, m))
            self.assertEqual(
                sorted(sorted(v) for v in direct.values()),
                sorted(sorted(v) for v in scroll.merged(support, order)),
            )
        first = scroll.remain([(1, (2, 31)), (-1, (8, 25))])
        self.assertEqual(first, {0, 5})

        # The resultant directly from the last two full equations, without a Sylvester expansion.
        def leading(h):
            def c(t):
                return pow(t, h, 11) * 6 ** scroll.P[t] % 11

            a, b = -c(2), c(8)
            u = 115 * c(4) * b**3 + 48 * c(10) * a * b**2 + 345 * c(16) * a * a * b
            v = 484 * c(16) * b**3
            p = (
                1088 * c(7) * b**4
                + 1088 * c(13) * a * b**3
                + 1632 * c(19) * a * a * b * b
                + 10640 * c(25) * a**3 * b
                + 30680 * c(31) * a**4
            )
            q = (3872 * c(19) * b + 9680 * c(25) * a) * b**3
            return (u * (q // 121) - (v // 121) * p) % 11

        self.assertEqual({h for h in range(10) if not leading(h)}, {2, 6})

    def test_absolute_exposure(self):
        d = json.loads((HERE / "scroll.json").read_text())
        self.assertEqual(sum(m for c, m in d["same_sector"]), 2479)
        self.assertEqual(sum(len(u) for x, y, n, u in d["second_pass"]), 19)
        self.assertEqual(
            sum(h * (h - 1) * (h - 2) * v // 6 for h, v in enumerate(d["class_sizes"])),
            3225 + 61 * 4 + 26 * 20,
        )
        for x, y, n, us in d["second_pass"]:
            self.assertIn(n, [3, 5])
            for z, *_ in us:
                self.assertEqual(sum(z), 37)

                def aligned(t, x=x, z=z):
                    return all(
                        (t * (j - i - u * 7 * (z[0] - x[0]))) % 33 == 0
                        for i, j, u in zip(x, z, scroll.V[1], strict=True)
                    )

                self.assertTrue(aligned(3))
                self.assertFalse(aligned(1))

    def test_diagonal_and_singular_floors(self):
        # Adding powers cannot decrease a floor sum. Check the original two-axis law.
        for n in range(61):
            for v in scroll.V.values():
                for j in range(5):
                    self.assertGreaterEqual(
                        (v[j] - n) // 33 + (v[(j - 1) % 5] + 2 * n) // 33, 0
                    )
        # Calibration at degree 38.
        x = (21, 6, 0, 0, 0, 11)
        y = (0, 0, 3, 15, 9, 11)
        self.assertEqual(len(scroll.two(x, y, 1)), 1)
        self.assertTrue(all(not scroll.two(x, y, n) for n in range(2, 13)))


class Retention(TestCase):
    def test_cut(self):
        data = json.loads((HERE / "scroll_thick.json").read_text())
        balances = []
        for (d, v, n, k, rank), slots in zip(
            data["ranks"], [387, 360, 339], strict=True
        ):
            calc = counts(d, v)
            self.assertEqual((n, k), (calc["full"], calc["full"] - calc["kept"]))
            # h=2 occurs in both coefficient slots on the same cut.
            second = 0
            for u in terms(d - 2):
                if all(
                    16 * u[j]
                    - 8 * u[j - 1]
                    + 4 * u[j - 2]
                    - 2 * u[j - 3]
                    + u[j - 4]
                    + v[j]
                    >= 0
                    for j in range(5)
                ):
                    second += sum(u[i] == u[i - 2] == 0 for i in range(5))
            self.assertEqual(sum(calc["forbidden"]) + second, slots)
            self.assertEqual(rank, k)
            balances.append(n - rank - (30 * d * d - 15 * d + 10 - 803))
        self.assertEqual(balances, [-23, -27, 14])
        for cost, d, n, c, v, k, b in data["windows"]:
            limit = cost - 11 * d - 5 * (c - 8)
            self.assertEqual(
                n,
                sum(
                    (-1) ** i * comb(5, i) * comb(limit - 17 * i + 4, 4)
                    for i in range(1 + limit // 17)
                ),
            )
            self.assertEqual(k, counts(d, v)["kept"])
            self.assertEqual(k - b, 30 * d * d - 15 * d + 10 - 803)

    def test_laurent(self):
        r = json.loads((HERE / "scroll_modes.json").read_text())
        boxes = json.loads((HERE / "scroll_boxes.json").read_text())
        self.assertEqual(r["hi"], boxes["cap"])
        self.assertEqual(boxes["starts"], comb(38, 5))
        self.assertEqual(boxes["remaining"] + boxes["coverage"][-1], 33**4)
        l = r["lo"]
        v = r["hi"]
        self.assertEqual(sum(v), 164)
        self.assertEqual(184205, r["starts"])
        # Number of bounded compositions in the strict box, by inclusion/exclusion.
        total = 0
        for bit in product(range(2), repeat=6):
            shift = sum(b * (t - s + 1) for b, s, t in zip(bit, l, v, strict=True))
            for num in (131, 164):
                left = num - sum(l) - shift
                if left >= 0:
                    total += (-1) ** sum(bit) * comb(left + 5, 5)
        self.assertEqual(total, r["starts"])
        a = scroll.V[1]
        b = [(22 * x + 32 * (j == 4)) % 33 for j, x in enumerate(a)]
        self.assertEqual(b, [22, 22, 22, 22, 21, 22])
        ts = (2, 8, 3, 9, 25, 16)
        for t, q, x in zip(ts, r["cubics"], r["offsets"], strict=True):
            self.assertEqual(sum(q), 3)
            self.assertEqual(x[-1], 11 * q[-1])
            for i in range(5):
                self.assertEqual(2 * x[i] + x[(i - 1) % 5], 33 * q[i])
            self.assertEqual(
                [(i - j) % 33 for i, j in zip(b, x, strict=True)],
                [(t * s + 32 * (j == 4)) % 33 for j, s in enumerate(a)],
            )
        for d, k in r["amplitudes"]:
            self.assertEqual(k, 495)
            self.assertTrue(all((t - 22) * d % 33 for t in ts))
        self.assertEqual([t for t in ts if (t - 22) * 11 % 33 == 0], [25, 16])
        self.assertEqual(r["order_three"], [1001, 495])
        for b in boxes["examples"]:
            for t in range(33):
                for i in range(5):
                    w = v[i:5] + v[:i] + v[5:]
                    self.assertLess(
                        sum(
                            c - ((c - x - t * s) % 33)
                            for c, x, s in zip(w, b, a, strict=True)
                        ),
                        131,
                    )

    def test_extensions(self):
        data = json.loads((HERE / "scroll_boxes.json").read_text())

        def ready(v, t, b):
            return any(
                sum(
                    c - ((c - x - t * s) % 33)
                    for c, x, s in zip(
                        v[i:5] + v[:i] + v[5:], b, scroll.V[1], strict=True
                    )
                )
                >= 131
                for i in range(5)
            )

        for key in ["extension", "extension_three"]:
            failed, zero, _ = data[key][-1]
            self.assertEqual(zero, 0)
            n, count, rep = data[key][-2]
            self.assertEqual(failed + 1, n)
            self.assertGreater(count, 0)
            for j in range(6):
                b = [0] + rep + [(n - sum(rep)) % 33]
                b[j] += 395 - n
                self.assertFalse(any(ready(data["cap"], t, b) for t in range(33)))
                if key == "extension_three":
                    a = {
                        t % 3
                        for t in range(33)
                        if ready([32, 32, 26, 26, 32, 32], t, b)
                    }
                    second = {
                        t % 3
                        for t in range(33)
                        if ready([32, 32, 28, 32, 26, 32], t, b)
                    }
                    self.assertLessEqual(len(a), 1)
                    self.assertTrue(all((u + 1) % 3 not in second for u in a))

    def test_triangle(self):
        data = json.loads((HERE / "scroll_triangle.json").read_text())
        r = json.loads((HERE / "scroll_boxes.json").read_text())
        q = data["extension"]
        self.assertTrue(
            all(u >= v for u, v in zip([7699] + data["remaining"], data["remaining"]))
        )
        self.assertEqual(q[0][1], data["remaining"][-1])
        self.assertEqual(q[-1][1], 0)
        self.assertLessEqual(q[-2][0], 395)
        degree, count, rep = q[-2]
        self.assertGreater(count, 0)
        b = [0] + rep + [(degree - sum(rep)) % 33]

        def legal(cap, t, w):
            for i in range(5):
                v = cap[i:5] + cap[:i] + cap[5:]
                if (
                    sum(
                        c - ((c - x - t * s) % 33)
                        for c, x, s in zip(v, w, scroll.V[1], strict=True)
                    )
                    >= 131
                ):
                    return True
            return False

        for axis in (0, 3, 5):
            w = b.copy()
            w[axis] += 395 - degree
            self.assertFalse(any(legal(r["cap"], t, w) for t in range(33)))
            slots = [set() for _ in range(3)]
            for i, j, s, cap, rank in data["ranks"]:
                if rank != 495:
                    continue
                self.assertEqual({(i - 22) % 3, (j - 22) % 3} - {0}, {s} - {0})
                slots[s].update(t % 3 for t in range(33) if legal(cap, t, w))
            self.assertLessEqual(len(slots[0]), 1)
            for x in slots[0]:
                self.assertNotIn((x + 1) % 3, slots[1])
                self.assertNotIn((x - 1) % 3, slots[2])

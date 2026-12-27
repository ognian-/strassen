"""Independent finite controls for switching the origin and installing punctures."""

from collections import Counter
from functools import cache
from itertools import combinations, product
from unittest import TestCase

from composition.fiftyfour import _walkmenus as m
from composition.fiftyfour import switchprice as s
from composition.fiftyfour import walkfaces as f
from composition.fiftyfour.common import past
from composition.liv_pilot.punctures import cells, ordered, ray_reader, spatial, third


def decision(n, groups):
    """Minimize over explicit subsets of histories, with and without a budget."""

    @cache
    def solve(S, h):
        if all(len(S.intersection(g)) <= 1 for g in groups):
            return 0
        if not h:
            return float("inf")
        trials = []
        for j in range(n):
            t = frozenset(i for i in S if i & (1 << j))
            if t and t != S:
                trials.append(len(S) + solve(t, h - 1) + solve(S - t, h - 1))
        return min(trials)

    a = frozenset(range(1 << n))
    h = next(i for i in range(n + 1) if solve(a, i) != float("inf"))
    return [h, solve(a, n), solve(a, h)]


class Switches(TestCase):
    def test_decisions(self):
        for n in range(1, 7):
            A, B = s.physical(n)
            for groups in (A, B):
                self.assertEqual(s.early(n, groups)[:3], decision(n, groups))
                for g in groups:
                    self.assertLessEqual(
                        s.late_summary(n, [g])["by_class"][0], s.fixed(n, g)
                    )

    def test_simultaneous_flips(self):
        for n in (3, 5, 7, 9, 11, 15, 21, 25, 27, 35):
            for d in range(1, n):
                w = {}
                p = 0
                while p not in w:
                    w[p] = 1 if not w or len(w) % 2 else -1
                    p = (p + d) % n
                for i in range(n):
                    if i in w:
                        continue
                    p = i
                    while p not in w:
                        w[p], w[-p % n] = 1, -1
                        p = (p + d) % n
                for a in (0, d):
                    self.assertTrue(
                        all(w[i] == -w[(2 * a - i) % n] for i in range(n) if i != a)
                    )

    def test_phase_and_depth(self):
        for n, a in enumerate(past(54, "switchprice"), 1):
            m = n // 2
            if n % 2 == 0:
                best = min((4 * 2**n + (m - i - 4) * 2 ** (n - i), i) for i in range(m))
                self.assertEqual(a["full"]["early"][1], best[0])
                self.assertEqual(a["phase_max"], 2 * (2**m - 1))
            self.assertEqual(a["periodic"]["early"][0], n - int(n not in (1, 3)))
        self.assertEqual(
            past(54, "switchprice")[-1]["periodic_damaged"]["early"][1], 34240
        )


class Balanced(TestCase):
    def test_footprints(self):
        for n in range(1, 6):

            def closed(p, n=n):
                x, y = p
                return max(abs(x), abs(y), abs(x - y)) <= n - 1

            V = [p for p in product(range(-n, n + 1), repeat=2) if closed(p)]
            for (p, _, r, _), mask in zip(cells(n), f.sides(n), strict=True):
                if r < n:
                    self.assertEqual(mask, 63)
                    continue
                x, y = p
                attachment = [
                    u
                    for u in V
                    if (3 * u[0] - x) ** 2 + (3 * u[1] - y) ** 2 <= 5
                    and abs(3 * u[0] - x - 3 * u[1] + y) <= 2
                ]
                expected = 0
                for a, b in attachment:
                    for j, v in enumerate((a, b, b - a, -a, -b, a - b)):
                        if v == n - 1:
                            expected |= 1 << j
                self.assertEqual(mask, expected)

    def test_small_omissions(self):
        for free in (False, True):
            d = f.prices(2, free)
            U = f.sides(2)
            allowed = [i for i, (_, _, r, _) in enumerate(cells(2)) if r == 2 or free]

            def disjoint(H, U=U):
                return all(not (U[i] & U[j]) for i, j in combinations(H, 2))

            self.assertEqual(
                [sum(map(disjoint, combinations(allowed, k))) for k in range(5)],
                d["omissions"] + [0],
            )
        self.assertEqual(f.prices(3, False)["through_six_losses"][:3], [48, 78, 126])

    def test_spatial_face_counts(self):
        for n in range(3, 26):
            E, T = f.patch(n)
            self.assertEqual(len(E) - len({a for a, _ in E}) + 1, len(T))
            self.assertEqual(Counter(a for a, b in E), Counter(b for a, b in E))
            self.assertEqual(len(T), f.forced(n))
        self.assertEqual(
            [a[1] for a in past(54, "walkfaces")["face_hist"]], [1, 2, 4, 5, 7, 9, 10]
        )

    def test_last_exits_against_raw_traversal(self):
        def count(u, remaining):
            if not remaining:
                return int(u == (0, 0))
            return sum(count(v, remaining - {(x, v)}) for x, v in remaining if u == x)

        for k, expected, _, _ in past(54, "walkorders")["decoded"]:
            edges, _ = f.patch(k * (k + 1) // 2)
            self.assertEqual(count((0, 0), edges), expected)

    def test_blocker_duality(self):
        for U in ((3, 5, 6), (8, 15, 7), (1, 6, 12), (7, 11, 13, 14)):
            A = m.blockers(U)
            for I in range(16):
                self.assertEqual(any(v & I == v for v in U), all(v & I for v in A))

    def test_orders_recomputed(self):
        R, _, _, _ = m.pack(3)
        W = past(54, "walkmenus")
        for t in ("word", "free"):
            for name, d in W["sites"][t].items():
                menu = set(d["early"])
                read = ray_reader(
                    3, [p for i, (p, *_) in enumerate(cells(3), 1) if i in menu]
                )
                seen = {}
                for r in R:
                    w = read(spatial(r["word"]))
                    u, k = ordered(w)
                    key = r[name], u, k if t == "word" else third(u, k)
                    self.assertEqual(seen.setdefault(key, r[t]), r[t])
                self.assertEqual(len(menu), d["prices"][0][0])
                for b, i, j in d["rules"]:
                    self.assertNotEqual(R[i][t], R[j][t])
                    self.assertEqual(R[i][name], R[j][name])
                    self.assertTrue(
                        all(
                            set(b) & H
                            for H in m.cuts(R, i, j, "K" if t == "word" else "Q")
                        )
                    )
                self.assertEqual(len(menu), len(d["spares"][-1]))
        self.assertEqual(W["linear"]["power"]["time"]["marked"][0], [4])

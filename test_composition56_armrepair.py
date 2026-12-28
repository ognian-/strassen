"""Cross-check grouped masks with literal lane labels."""

import unittest
from functools import cache
from itertools import permutations

from composition.fiftyfour.common import past


def literal(case, heading, told):
    w, h, a, b, f = case
    active = "A" * a + "B" * b + "C" * f + "W"

    @cache
    def legal(t, status):
        z = w[max(0, t - h + 1) : t + 1]
        return [
            q
            for q in permutations(range(len(active)), len(z))
            if all(status[i] in (y, "C", "W") for i, y in zip(q, z, strict=True))
        ]

    def delta(p, q):
        return sum(1 << j for j, x in enumerate(p) if x != q[j])

    def plus(u, b, m):
        n = b.bit_count()
        return (
            u + n
            if heading == 0
            else u + (b & ~m).bit_count()
            if heading == 1
            else max(u, n)
        )

    def worst(choices):
        value = max(u for u, M in choices)
        return value, set().union(*(M for u, M in choices if u == value))

    def choose(choices):
        value = min(u for u, M in choices)
        return value, set.intersection(*(M for u, M in choices if u == value))

    def tomorrow(t, p, m, status, stage, k, calendar):
        if t == len(w) - 1:
            return 0, {k}
        return future(
            t + 1,
            p[1:] if len(p) == h else p,
            m >> int(len(p) == h),
            status,
            stage,
            k,
            calendar,
        )

    @cache
    def future(t, p, m, status, stage, k, calendar):
        all = []
        for q in legal(t, status):
            if not stage and p != q[:-1]:
                continue
            u = delta(p, q)
            v, U = respond(t, q, m | u, status, stage, k, calendar)
            all.append((plus(v, u, m), U))
        return choose(all)

    @cache
    def respond(t, p, m, status, stage, k, calendar):
        options = []
        if calendar[0] != t:
            options.append(tomorrow(t, p, m, status, stage, k, calendar))
        for i, x in enumerate(status[:-1]):
            if stage == 0 and x == "C":
                for c, y in enumerate("AB"):
                    second = (
                        [(-1, -1)]
                        if not told
                        else [(-2, -1)]
                        + [
                            (r, j)
                            for r in range(t + 1, len(w))
                            for j in range(len(status) - 1)
                        ]
                    )
                    for label in second:
                        options.append(
                            after(
                                t,
                                p,
                                m,
                                status[:i] + y + status[i + 1 :],
                                1,
                                1 + c,
                                label,
                            )
                        )
            if stage == 1 and calendar in ((-1, -1), (t, i)):
                j = 3 if x != active[i] else "ABC".index(x)
                options.append(
                    after(
                        t,
                        p,
                        m,
                        status[:i] + "_" + status[i + 1 :],
                        2,
                        3 + 4 * (k - 1) + j,
                        (-2, -1),
                    )
                )
        return worst(options)

    @cache
    def after(t, p, m, status, stage, k, calendar):
        options = []
        for q in legal(t, status):
            d = delta(p, q)
            v, U = tomorrow(t, q, m | d, status, stage, k, calendar)
            options.append((plus(v, d, m), U))
        return choose(options)

    ans = future(0, (), 0, active, 0, 0, (-1, -1))
    for fn in (legal, after, future, respond):
        fn.cache_clear()
    return ans


class Partial(unittest.TestCase):
    def test_named(self):
        cases = past(56, "armrepair")["cases"]
        for k in (0, 6, 7, 9):
            c = cases[k]
            for told, name in [(False, "hidden"), (True, "told")]:
                for j in range(3):
                    v, M = literal(c["case"], j, told)
                    self.assertEqual(v, c[name][j])
                    if j < 2:
                        self.assertEqual(sorted(M), c[name][3 + j])

    def test_static(self):
        for c in past(56, "armrepair")["cases"]:
            w, h, *_ = c["case"]
            for m, (a, b, f), path, v in c["endpoints"]:
                if path is None:
                    continue
                for t, r in enumerate(path):
                    self.assertNotIn(r, path[max(0, t - h + 1) : t])
                    self.assertIn(r, range(-1, a + b + f))
                    if 0 <= r < a + b:
                        self.assertEqual(w[t], "A" if r < a else "B")
                self.assertEqual(v, [0] * 3)

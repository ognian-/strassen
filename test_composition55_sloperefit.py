from functools import cache
from itertools import product
from struct import iter_unpack, unpack
from unittest import TestCase

from composition.fiftyfive.sloperefit import global_cost, limits
from composition.fiftyfour._pascalstates import body
from composition.fiftyfour.common import past
from composition.fiftyfour.pascaldata import unpack as streams


def rankless(header, directory, body_words):
    a, b, n, k = unpack("<HHHH", header)
    desc = list(iter_unpack("<HB", directory))
    starts = [i for i, q in desc] + [body_words]
    assert len(desc) == k

    def allowed(i, h):
        _, uv = desc[i]
        u, v = divmod(uv, 16)
        D = starts[i + 1] - starts[i]
        return any(
            (h * (u + v) + 22 * e + 63) // 64 == D for e in range(min(h, 1 << v) + 1)
        )

    # Independent DP counts all surviving boundary words by consumed length.
    bank = {0: (1, [])}
    for j in range(k):
        avail = {}
        for p, (c, L) in bank.items():
            for h in (a, b) if j + 1 < k else (n - p,):
                if 0 < h <= b and allowed(j, h):
                    avail[p + h] = (c + avail.get(p + h, [0])[0], L + [h])
        bank = avail
    return bank[n]


class SlopeRefit(TestCase):
    def test_header_only(self):
        old = past(54, "pascalstates")["files"]
        new = past(55, "sloperefit")["files"]
        for (_, _, X), src, r in zip(
            streams(past(54, "pascaldata")), old, new, strict=True
        ):
            L = src["models"]["pair.select"]
            plans = [
                [*L["lengths"], [[h, q, u, v, e] for q, h, u, v, e in L["blocks"]]],
                *[z["plan"] for z in r["fits"][1::2]],
            ]
            for a, b, B in plans:
                plan = (a, b, 0, [[h, u, v, e] for h, q, u, v, e in B])
                data = body(X, [q for _, q, *_ in B], plan)
                words = sum((h * (u + v) + 22 * e + 63) // 64 for h, q, u, v, e in B)
                offset = 8 * (1 + words)
                self.assertEqual(
                    rankless(data[:8], data[offset : offset + 3 * len(B)], words),
                    (1, [h for h, *_ in B]),
                )

    def test_cost(self):
        @cache
        def exact(choices, c):
            if len(choices) == 1:
                return 0
            return min(
                f
                + max(exact(tuple(v for v in choices if v[i] == s), c) for s in (0, 1))
                for i, f in enumerate(c)
                if len({v[i] for v in choices}) > 1
            )

        for n in range(1, 7):
            c = tuple(i * i + 1 for i in range(n))
            for a in range(n + 1):
                for b in range(a, n + 1):
                    C = tuple(v for v in product((0, 1), repeat=n) if a <= sum(v) <= b)
                    self.assertEqual(exact(C, c), global_cost(c, list(range(a, b + 1))))

    def test_counts(self):
        for h, w, v in product(range(1, 9), range(2, 20), range(1, 8)):
            for D in range(1, 6):
                E = [
                    i
                    for i in range(min(h, 1 << v) + 1)
                    if (h * w + 22 * i + 63) // 64 == D
                ]
                self.assertEqual(limits(h, w, v, D), (E[0], E[-1]) if E else None)

from collections import Counter
from itertools import product
from math import comb
from unittest import TestCase

import numpy as np

from composition.fiftyfour import _editables as edit
from composition.fiftyfour import _sender as se
from composition.fiftyfour.common import past
from composition.fiftyfour.splices import insert, remove
from composition.fiftyfour.wordjets import pos


def literal(X, E):
    n = len(X).bit_length() - 1
    R = range(len(X))

    def codes(rows):
        st = {}
        return [st.setdefault(k, len(st)) for k in rows]

    q = codes(X)
    while True:
        t = codes(
            (
                q[i],
                *(q[i | 1 << j] for j in range(n)),
                *(q[i & ~(1 << j)] for j in range(n) if E >> j & 1),
            )
            for i in R
        )
        if q == t:
            return len(set(q))
        q = t


class EditableTests(TestCase):
    def test_formula(self):
        for X in product((0, 1), repeat=8):
            live = edit.live(np.array(X)).tolist()
            for E in range(8):
                P = 7 ^ E
                price = sum(
                    1 << (L & E).bit_count()
                    for p, L in enumerate(live)
                    if not p & E and not P & ~(p | L)
                )
                self.assertEqual(literal(X, E), price)

    def test_old(self):
        x = edit.ten()
        self.assertEqual(
            [x[j] for j in (953, 954, 955)], [-(2**30), -(2**30), -(2**29)]
        )
        self.assertEqual(len(set(edit.live(edit.ids(x)))), 1024)
        checks = past(54, "permissions")
        for i, k in enumerate(checks["order"]):
            s = checks["overall"][k]
            for j in (0, -1):
                self.assertEqual(
                    s["layer"][j][0],
                    sum(a[k][0 if not j else 1] for a in past(24, "union")["menus"]),
                )
            self.assertLess(s["pair"][0][0], 0)
            self.assertGreater(s["pair"][1][0], 0)
            low, sched, base, greedy, steps = s["chain"]
            self.assertEqual(sorted(sched), sorted(steps))
            self.assertGreater(low, base)
            self.assertLessEqual(low, greedy)

    def test_permissions_direct(self):
        # Independent equality refinement in one actual menu including
        # each source and either alias. Test a new point inside the cube.
        X = edit.historical(0)["actual"]
        E = 1 << 12
        G = past(54, "permissions")["each"][0][1]
        q = edit.ids(X)
        bit = np.arange(16384)
        for _ in range(16):
            grouped = edit.ids(
                np.stack(
                    [q, q[bit & ~E], *[q[bit | 1 << j] for j in range(14)]], axis=1
                )
            )
            if len(set(q)) == len(set(grouped)):
                break
            q = grouped
        else:
            self.fail("incomplete")
        _, ix = np.unique(q, return_index=True)
        same = np.array(
            [
                np.all(X[:, i] == X[:, j], axis=(1, 2))
                for i in range(12)
                for j in range(i)
            ]
        ).T
        a = np.all(X[:, :, 0] == X[:, :, 1], axis=(1, 2))
        tm = np.concatenate((same, a[:, None]), axis=1)
        for i in range(14):
            tm &= tm[bit | 1 << i]
        tm &= tm[bit & ~E]
        counts = np.ones(len(ix), dtype=np.int64)
        for i in range(1, 12):
            counts += ~tm[ix, i * (i - 1) // 2 : i * (i + 1) // 2].any(axis=1)
        self.assertEqual(
            int((counts * (2 - tm[ix, -1])).sum()), G["layer"][0][0] + G["single"][12]
        )

    def test_integer(self):
        def rows(n):
            return [
                (
                    v & 1,
                    v.bit_count(),
                    (v & 0x5555).bit_count(),
                    sum(comb(i, 2) for i in range(n) if v >> i & 1),
                    sum(comb(i, 4) for i in range(n) if v >> i & 1),
                )
                for v in range(1 << n)
            ]

        self.assertEqual(len(set(rows(14))), 16384)
        data = past(54, "maskjets")
        results = Counter()
        for i, k, rev, _, _, rank, degree, _, _, options in data["14"]["table"]:
            self.assertEqual(rank, degree)
            self.assertTrue(all(y[1:4] == [4, 2, 10] for y in options[:2]))
            if k == "ties" and options[2][2] == 1:
                results[i, rev] += options[2][4]
        self.assertEqual(results, {(1, 1): 2, (5, 1): 2, (8, 1): 1, (14, 1): 1})
        for i, j, _, (u, a, b, s, d) in past(54, "maskpolicy")["single"]:

            def key(x, j=j):
                y = int(f"{x:014b}"[::-1], 2)
                return (
                    y & 1,
                    y.bit_count(),
                    (y & 0x5555).bit_count(),
                    pos(y, 14, 1)[j],
                )

            self.assertEqual(key(a), key(b))
            T = edit.historical(i)["ties"][:, s, 0, d - 2]
            self.assertTrue(T[a] & T[b])
            self.assertFalse(T[a | u] & T[b | u])
            self.assertEqual(u.bit_count(), 1)

    def test_stream(self):
        states = past(54, "splices")
        self.assertEqual({(g[3], g[4]) for g in states["physical"]}, {(20, 20)})
        for k, x, m, h, z, _, _, _, op in states["whole"]:
            self.assertEqual(z, (2047 + m) // m)
            for L, s in enumerate(op):
                if s is None:
                    continue
                n, j, a, b, v, w = s
                self.assertEqual(a % m, b % m)
                self.assertNotEqual(v, w)
                for q, r in ((a, v), (b, w)):
                    text = f"{q:0{n}b}"
                    t = (
                        text[: n - j - 1] + text[n - j :]
                        if L
                        else text[: n - j] + "0" + text[n - j :]
                    )
                    self.assertEqual(int(t, 2) % m, r)
                    if L:
                        self.assertEqual(insert(remove(q, j), j, q >> j & 1), q)
        self.assertEqual(
            [max(v[1] for v in A) for _, A in states["rescans"][se.PILOT]], [2, 2, 1]
        )

    def test_chart(self):
        for x in range(2, 12):
            A = range(x, x**3)
            for jet in (False, True):
                seen = Counter()
                for w in A:
                    a, b = divmod(w // x, x)
                    f = 2 * a + b if jet else a - b
                    seen[w % x, w % (x - 1), f % (x + 1)] += 1
                self.assertEqual(
                    sum(r == 2 for r in seen.values()),
                    x * max(3 * x - 7, 0) if jet else (x % 2) * len(A) // 2,
                )
        for r, s, F in past(54, "jetlattice")["smith"]:
            self.assertEqual(sum(x.bit_length() - 1 for x in F), r * s)
            self.assertEqual(sum(x > 1 for x in F), s)

    def test_sender(self):
        for s, _, cuts, records in past(54, "wordjets")["menu"]:
            W, rows, g = se.channel(s)
            for i, (size, _, n, tried, words) in enumerate(records):

                def address(x, i=i, tried=tried, W=W):
                    if i == 0:
                        return tuple((x & k).bit_count() % 2 for k in tried)
                    mod = (None, 2**30, 2, 3)[i]
                    v = pos(W[x], 11, 1)
                    return tuple(v[k] % mod for k in tried)

                keys = {u: address(u) for u in se.MESSAGES}
                self.assertEqual(len(set(keys.values())), n)
                self.assertTrue(all(keys[x] != keys[y] for x in g for y in g[x]))
                for cut, word in zip(cuts, words, strict=True):
                    c = dict(zip(se.MESSAGES, word, strict=True))
                    self.assertEqual(
                        sum(1 << j for j, ch in enumerate(word) if ch == "0"), cut
                    )
                    self.assertEqual(
                        len(set(zip(keys.values(), c.values(), strict=True))), n
                    )
                    self.assertTrue(
                        all(len(r) == len({c[x] for x in r}) for r in rows.values())
                    )

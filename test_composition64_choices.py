"""Independent reception, arithmetic and prefix checks for LXIV choices."""

import unittest
from collections import Counter
from itertools import product
from math import comb, factorial

from composition.fortyseven.common import past


def get(k):
    return past(64, "choices" + k)


def rank(A):
    B = [list(x) for x in A]
    pos = 0
    for j in range(len(B[0])):
        i = next((k for k in range(pos, len(B)) if B[k][j] % 101), None)
        if i is None:
            continue
        B[pos], B[i] = B[i], B[pos]
        v = pow(B[pos][j], -1, 101)
        for k in range(pos + 1, len(B)):
            a = v * B[k][j] % 101
            B[k] = [(x - a * y) % 101 for x, y in zip(B[k], B[pos])]
        pos += 1
    return pos


class TestChoices(unittest.TestCase):
    def test_calendar(self):
        for runs, hist, cost, trials, C in get("four"):
            n = sum(runs) // 2 + 1
            X = 0
            for s, L in C:
                r = n - len(s)
                a = comb(n - r + 1, r)
                X += factorial(n - r) * (a + (comb(n, r) - a) * len(L))
            self.assertEqual(X, cost)
            if n <= 5:
                self.assertGreaterEqual(trials, cost)
        self.assertEqual([x[2] for x in get("four") if sum(x[0]) == 6], [44])

    def test_stops(self):
        a = get("header")
        self.assertEqual([w[3] for w in a["tries"]], [36, 43, 44, 4, 6, 6])
        self.assertEqual(a["control"][0], 16)
        for b, (header, words, spent), stats in get("book")["controls"]:
            self.assertEqual(stats[0], 17)
            self.assertEqual(max(t for (u, t, l), n in stats[4] if not u), 11)
            self.assertEqual(max(w[0] for w in words), 8 - b)
            boxes = {}
            for i, (l, v) in enumerate(words):
                h = dict(header)[l]
                for x in [h, *[h ^ (1 << j) for j in range(b)]]:
                    for y in [v, *([v ^ (1 << j) for j in range(l)] if x == h else [])]:
                        self.assertEqual(boxes.setdefault((x, y), i), i)
            for i, (l, v) in enumerate(spent):
                self.assertEqual(boxes.get((dict(header)[l], v), i), i)

    def test_calendar_messages(self):
        A = get("triple")
        self.assertEqual([sum(q[8] for q in x[-1]) for x in A["gaps"]], [0, 0, 2])
        self.assertEqual(A["supplier"]["activated"][0], 524)
        self.assertEqual(A["supplier"]["fixed"][0], 536)
        # Match every unordered reception for a mixed error budget on K=4.
        for diff, examples, short in A["copies"].values():
            self.assertEqual(max(z for _v, _tag, z in short), 1)
            for k, v, w in examples[:5]:
                for tag, a in ((1, v), (2 if k > 2 else 0, w)):
                    for e in diff:
                        pool = sum(
                            y * x for i, (x, y) in enumerate(zip(a, e)) if i != tag
                        )
                        self.assertGreaterEqual(abs(pool) + abs(a[tag] * e[tag]), k)
        for early in (False, True):
            positions = (
                ([0] + [1] * 3 + [2] * 3 + [3])
                if not early
                else [0] * 4 + [1] + [2] * 3 + [3]
            )
            tag = 2 if early else 1
            for words in (
                (("0101", 0), ("1101", 0), ("1010", 1), ("1011", 1)),
                [
                    (a + a + b + b, 2 * int(a) + int(b))
                    for a, b in product("01", repeat=2)
                ],
            ):
                seen = {}
                for w, reply in words:
                    for loss in range(len(positions)):
                        for error in range(-1, len(positions)):
                            y = tuple(
                                sorted(
                                    (p == tag, int(w[p]) ^ (error == i))
                                    for i, p in enumerate(positions)
                                    if i != loss
                                )
                            )
                            self.assertEqual(seen.setdefault(y, reply), reply)

    def test_parents(self):
        M = [v for v, x in past(61, "choicesexpiry")["paid"]["original"]]
        for t, U, V, P, R in get("parents"):
            self.assertEqual(len(R[0][1]), {42: 2, 43: 16, 44: 14}[t])
            self.assertEqual(min((q[3][0], q[0]) for q in R), (12, [65, 61]))
            for H, C, pairs, *_ in R:
                E = 0
                for i in H:
                    E |= M[i]
                for a, b, f, g, d in pairs:
                    self.assertGreater(d.bit_count(), 1)
                    self.assertFalse(d & E)
                    responses = []
                    for i in (a, b):
                        for A in C[i]:
                            v = any(
                                j != g and A[j] != f and not (d & ~M[x])
                                for j, x in enumerate(V)
                            )
                            responses.append((i, v))
                    self.assertEqual(len(set(responses)), 2)
                    self.assertEqual(len({v for _, v in responses}), 2)

    def test_window_exclusions(self):
        from composition.sixtyone.choicesboxes import fork

        for n, R, N in zip([3, 4], get("all"), [6, 1410]):
            _P, _G, _W, _A, maps = fork(n)
            self.assertEqual(sum(m for C, m, t in R), N)
            self.assertTrue(all(q[0] == "fail" and len(q[1]) <= 6 for C, m, q in R))
            for C, m, q in R:
                M = [{j for j, v in enumerate(maps) if v[x] == y} for x, y in C]
                self.assertEqual(len(set.union(*M)), len(maps))
                self.assertTrue(
                    all(t - set().union(*(s for s in M if s is not t)) for t in M)
                )
        self.assertEqual(get("windows")["extra"][0][1], [5, 2, 3, 2])

    def test_retention(self):
        A = get("free")
        self.assertEqual(A["counts"], [4137175, 2644899, 10628])
        self.assertEqual(sum(q[4] for q in A["pairs"]), 2884)
        self.assertEqual(sum(v for k, v in A["stops"]), A["counts"][2])
        self.assertEqual(max(q[6] for q in A["pairs"]), 81)

    def test_split(self):
        for h, mix, arm, K, k, R in get("step"):
            self.assertEqual(len({tuple(z[: k + 1]) for w, z in R}), 1)
            self.assertGreater(len({w[k] for w, z in R}), 1)
            for l, (w, z) in zip(K, R):
                self.assertEqual(len(w), l + 44 + (not l % 2))
                self.assertEqual(max(z), 26)
                self.assertEqual(sum(type(u) == list for u in w), 3)

    def test_periods(self):
        old = {
            i: z[0]
            for t in ("choicesperiod", "choicesperiodfine", "choicesperiodtail")
            for i, k, r, n, a, c, *z in past(63, t)
            if k >= 0
        }
        old[1] = [3000000, 96000000, 121000000]
        count = Counter()
        for q, t, r, n, a, c, Q, *z in get("grow") + get("again"):
            if t < 0:
                continue
            w, x, M = z
            self.assertEqual(len(w), 3 * q - 2 * q // 3)
            self.assertEqual(w[:-7], old[q - 3])
            self.assertEqual(rank(M), r)
            self.assertEqual(
                max(M[i][j] for i in range(r) for j in range(len(x)) if not x[j] % Q), 0
            )
            count[q] += 1
        self.assertIn(17, count)
        self.assertEqual(set(count), set(range(4, 18)) - {12, 14})
        back = get("back")
        self.assertEqual([(z[0], z[3]) for z in back], [(9, 7112), (11, 25), (18, 41)])
        self.assertEqual(back[0][7], old[12][:-7])
        self.assertEqual(rank(back[0][9]), 21)
        w = next(z[7] for z in get("grow") if z[0] == 15)
        self.assertEqual(w[:21], back[0][7])
        self.assertEqual(w[:28], old[12])
        self.assertEqual([z[3] for z in get("cascade")], [27, 31, 41])

    def test_names_and_angles(self):
        for mode, j, mate, marked, prices in get("last"):
            self.assertEqual(len(marked), 15 if mode == "exposed" else 0)
            self.assertTrue(all(z[j] == z[j ^ 1] == 1 for z in marked))
            for h, forced, N, D, *_ in prices:
                if not forced:
                    self.assertEqual(N, comb(h + 2, 2))
        A = get("guard")
        self.assertEqual(min(c[0] for c in A["control"]), 1563)
        self.assertEqual(min(c[2] for c in A["plans"]), 1583)
        for z in (A, get("common")):
            for _, i, b, p, panels in z["plans"]:
                self.assertEqual(max(panels[t][0] for t in (0, 1, 6, 7)), b)
                self.assertEqual(sum(q[3] for q in panels[:2] + panels[6:8]), 0)

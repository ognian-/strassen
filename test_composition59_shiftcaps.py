"""Recheck physical words and the binary omission test independently."""

import unittest
from itertools import combinations, pairwise

from composition.fiftynine import shiftcaps as sc
from composition.fiftyseven.rightsets import read


def face_partition():
    # Preorder addresses, from a depth-four full binary decision tree.
    variables = iter([0, 1, 2, 3, 4, 5, 2, 6, 3, 4, 5, 6, 6, 1, 2])

    def branch(x, m):
        if m.bit_count() == 4:
            return [(x, m)]
        v = 1 << next(variables)
        assert not m & v
        return branch(x, m | v) + branch(x | v, m | v)

    return branch(0, 0)


def seven(faces):
    # A corner is a binary Q/H word. Client (x,m) fixes the choices x
    # at m and leaves the other positions as Z.
    centers = [
        1 ^ sum((((j & a).bit_count() ^ b) & 1) << j for j in range(8))
        for a in range(8)
        for b in (0, 1)
    ]
    routes = {}
    clients = {}
    representatives = {}
    for y, (x, m) in zip(centers, faces, strict=True):
        assert y.bit_count() & 1 and m.bit_count() == 4
        corners = [u for u in range(128) if u & m == x]
        representatives[y] = corners[0]
        for j, u in enumerate(corners):
            w = y ^ (1 << j)
            assert u not in routes and w not in representatives
            routes[u] = w
            representatives[w] = u
        # The entire face is accepted.
        q = m
        while True:
            clients.setdefault((x & q, q), y)
            if not q:
                break
            q = (q - 1) & m
    assert len(routes) == 128
    released = len(clients)
    # Assign the remaining clients injectively to even words and tails.
    seats = {w: [] for w in routes.values()}
    allowed = {
        (x, m): [routes[u] for u in range(128) if u & m == x]
        for m in range(128)
        for x in range(128)
        if x & m == x and (x, m) not in clients
    }

    def insert(q, seen):
        for w in sorted(allowed[q], key=lambda t: len(seats[t])):
            if w in seen:
                continue
            seen.add(w)
            if len(seats[w]) < 16:
                seats[w].append(q)
                return True
            for i, f in enumerate(seats[w]):
                if insert(f, seen):
                    seats[w][i] = q
                    return True
        return False

    for q in sorted(allowed, key=lambda a: len(allowed[a])):
        assert insert(q, set())
    for w, names in seats.items():
        for q in names:
            clients[q] = w
    assert len(clients) == 3**7
    from collections import Counter

    serial = Counter()
    seen = [set() for _ in range(13)]
    for (x, m), w in clients.items():
        suffix = serial[w]
        serial[w] += 1
        assert suffix < 16
        code = (w << 4) | suffix
        code = (code << 1) | (code.bit_count() & 1)
        for i in range(13):
            r = code & ~(1 << i)
            assert r not in seen[i]
            seen[i].add(r)
            # If one early bit is gone, decode the unique even neighbour.
            e = w ^ (1 << (i - 5)) if i >= 5 and w.bit_count() % 2 else w
            assert representatives[e] & m == x
    return released


def projected(w):
    """Predict all disjoint opposite swaps by projection, then play each order."""
    from composition.fiftysix.rebase import invariants

    def row(b):
        return sc.atlas()[1][b.bit_length() - 1] if b else (0,) * 30

    obs = [row(x) for x in sc.native(w)]
    M = [list(v) + [int(i == j) for j in range(len(w))] for i, v in enumerate(obs)]
    for c in range(30):
        for i in range(c + 1, len(M)):
            while M[i][c]:
                f = M[c][c] // M[i][c]
                M[c], M[i] = M[i], [x - f * y for x, y in zip(M[c], M[i])]
        assert abs(M[c][c]) == 1
    labels = sc.atlas()[0]
    P = sc.positions(w)
    exposed = [i for i, (a, b) in enumerate(pairwise(w)) if abs(a - b) == 8]
    change = {}
    lift = {}
    for i in exposed:
        p = list(P[i])
        b = w[i + 1]
        p[b], p[b + 1] = p[b + 1], p[b]
        change[i] = row(labels.get(sc.mask(tuple(p), b), 0))
        y = list(change[i]) + [0] * len(w)
        for c in range(30):
            f = y[c] // M[c][c]
            y = [x - f * v for x, v in zip(y, M[c])]
        assert not any(y[:30])
        lift[i] = y
    predicted = {}
    for d in range(1, len(exposed) + 1):
        for J in combinations(exposed, d):
            if any(j == i + 1 for i, j in pairwise(J)):
                continue
            basis = M[30:] + [lift[i] for i in J]
            r, b, index = invariants([[v[i + 30] for i in J] for v in basis])
            predicted[J] = (30 - d + r, 30 - d + b, index)
    for J, expected in predicted.items():
        s = list(w)
        for i in J:
            s[i], s[i + 1] = s[i + 1], s[i]
        alt = [row(x) for x in sc.native(s)]
        assert alt == [change[i] if i in J else x for i, x in enumerate(obs)]
        assert invariants(alt) == expected
        yield J, expected, max(map(sc.price, sc.positions(s)))


class Shifts(unittest.TestCase):
    def test_seven(self):
        self.assertEqual(seven(face_partition()), 148)
        U = [0, 1]
        for d in range(7):
            n = 1 << d
            U = [
                max(
                    U[i] + U[t - i] + min(U[i], U[t - i])
                    for i in range(max(0, t - n), min(n, t) + 1)
                )
                for t in range(2 * n + 1)
            ]
        self.assertEqual(U[-3:], [1995, 2059, 2187])
        self.assertTrue(all(U[s] <= 16 * s for s in range(127)))

    @classmethod
    def setUpClass(cls):
        cls.report = read("shiftcaps", 59)

    def test_physical(self):
        for (q, z, h), k in zip(self.report["controls"], (4, 5), strict=True):
            self.assertEqual(q[0], 32)
            self.assertEqual(q[2][0], [30, 29, 2])
            self.assertEqual((z[0], z[2][0]), (29 + k, [30, 30, 1]))
            self.assertEqual(h[0], 31 + k)
            self.assertEqual(h[2], [[30, 30, 1]] * h[0])
        self.assertEqual([x[0] for x in self.report["old_open"]], [44, 37])

    def test_delivery(self):
        from itertools import product
        from math import comb

        old = read("crossing", 57)
        q, z, h = old["Q"], old["Z"][0], old["protected"]
        u = q[:28] + read("highroute", 56)["prefix"][-1][-1]
        self.assertEqual(sc.checked(u, 13), [33, 13, [[30, 30, 1]]])
        self.assertEqual(q[:4], h[:4])
        self.assertNotEqual(q[:5], h[:5])
        self.assertEqual(z, h[:33])
        for n in range(1, 8):
            b = (3**n - 1).bit_length()
            capacity = 1 << (b - n)
            allowed = {}
            bank = [[] for _ in range(1 << n)]
            for x in product(range(3), repeat=n):
                # 0 needs the flexible Q/Z first path and 1 the Z/H path.
                # 2 is a request for Z, routable in either colour.
                allowed[x] = [
                    sum(d << i for i, d in enumerate(v))
                    for v in product(*[(j,) if j < 2 else (0, 1) for j in x])
                ]

            def put(x, visit, *, allowed=allowed, bank=bank, capacity=capacity):
                for i in sorted(allowed[x], key=lambda t: len(bank[t])):
                    if i in visit:
                        continue
                    visit.add(i)
                    if len(bank[i]) < capacity:
                        bank[i].append(x)
                        return True
                    for j, y in enumerate(bank[i]):
                        if put(y, visit):
                            bank[i][j] = x
                            return True
                return False

            for x in sorted(allowed, key=lambda x: len(allowed[x])):
                self.assertTrue(put(x, set()))
            self.assertEqual(sum(map(len, bank)), 3**n)
            for i, X in enumerate(bank):
                self.assertTrue(all(i in allowed[x] for x in X))
            seats = sum(comb(n, k) * (-(-(1 << k) // capacity)) for k in range(n + 1))
            self.assertEqual(seats > 1 << n, n >= 3)

    def test_merging(self):
        w = (10, 3, 2, 11, 3, 10, 2, 11)
        a, b = sc.split(w)
        for cap in range(1, 10):
            ways = 0
            for A in combinations(range(len(w)), len(a)):
                p, q = iter(a), iter(b)
                s = [next(p) if j in A else next(q) for j in range(len(w))]
                ways += int(max(map(sc.price, sc.positions(s))) <= cap)
            self.assertEqual(sc.paths(sc.network(a, b, cap)), ways)

    def test_erased_message(self):
        from math import comb

        certified = []
        for n in range(1, 60):
            B = (3**n - 1).bit_length()
            strict = sum(comb(n, k) * 2 ** (n - k) for k in range(n.bit_length()))
            if n in (3, 4, 5, 8):
                self.assertGreater(strict, 2 ** (B - 1))
            self.assertEqual((3**n - 2).bit_length() == B, n >= 3)
            r = n.bit_length()
            strict += sum(
                max(0, comb(n, k) * 2 ** (n - k) - 2**n * comb(n - r, k - r))
                for k in range(r, n + 1)
            )
            if strict > 2 ** (B - 1):
                certified.append(n)
        self.assertEqual(certified, [3, 4, 5, 6, 8, 10, 11, 13, 15, 17, 18, 20, 22])

        for n in (1, 2):
            early = ["Q", "H"] if n == 1 else ["QQ", "QH", "HH", "HQ"]
            pairs = [] if n == 1 else ["QZ", "ZH", "HZ", "ZQ"]
            codes = {}
            for i, t in enumerate(early):
                x = "".join(str(int(c == "H")) for c in t)
                x += str(x.count("1") % 2)
                codes[x + "0" * n] = t
                if n == 2:
                    codes[x + "11"] = pairs[i]
            codes["0" * n + "1" + "0" * (n - 1) + "1"] = "Z" * n
            self.assertEqual(len(set(codes.values())), 3**n)
            for i in range(2 * n + 1):
                full = {}
                heads = {}
                for code, client in codes.items():
                    x = code[:i] + "?" + code[i + 1 :]
                    self.assertNotIn(x, full)
                    full[x] = client
                    heads.setdefault(x[: n + 1], []).append(client)
                for group in heads.values():
                    for column in zip(*group):
                        self.assertFalse({"Q", "H"} <= set(column))

    def test_census(self):
        for cap, canonical, merged, rows in self.report["closed"]:
            self.assertEqual(canonical, [42, cap, [[30, 30, 1]]])
            self.assertGreater(merged[0], 0)
            for _, _, hist, unresolved in rows:
                self.assertEqual(dict(hist).get("pending", 0), len(unresolved))
        self.assertEqual(self.report["prefix"][1][1], 36128414)
        for _, _, n, h, _, _ in self.report["open"]:
            self.assertEqual(sum(h.values()), n)

    def test_defect(self):
        from collections import Counter

        for entry in read("resets", 58):
            results = list(projected(entry["source"]))
            self.assertTrue(results)
            bad = {J[0] for J, test, _ in results if len(J) == 1 and test[2] != 1}
            restored = [J for J, t, _ in results if set(J) <= bad and t[2] == 1]
            counts = Counter(t for J, t, _ in results)
            print(entry["peak"], len(results), bad, restored, counts)
            heights = Counter(h for _, t, h in results if t[2] == 1)
            print(heights)


if __name__ == "__main__":
    unittest.main()

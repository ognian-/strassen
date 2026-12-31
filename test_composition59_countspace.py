import unittest
from itertools import product

from composition.fiftynine import _paritywalk as path
from composition.fiftynine import _pivotrows as p
from composition.fiftynine import countspace as c


class Counts(unittest.TestCase):
    def test_controls(self):
        D = c.exterior()
        for i, k in ((7, 3), (14, 0), (11, 2), (13, 1)):
            _, a, b, r = D[i - 1]
            self.assertEqual((a, b), (-1, 1) if i in (7, 14) else (1, -1))
            self.assertEqual(r, [int(j == k) for j in range(4)])
        self.assertEqual([len(list(c.masks(j))) for j in (0, 3)], [2, 150])
        self.assertTrue(all(x == 1 for x in [D[6][3][3], D[13][3][0]]))

    def test_ledger(self):
        z = c.run()
        self.assertEqual([len(R) for k, R in z["ledgers"]], [12, 7])
        self.assertEqual([len(m["kept"]) for m in z["search"]], [0, 11])
        self.assertEqual(z["parity"]["graph"][0][1][1:], [7, 8])

    def test_parity(self):
        d = path.run()

        # Independent dense ranks on every path of one or two edges.
        def direct(r, b, g):
            mat = []
            for h in range(len(g) + 1):
                for i in range(2):
                    for j in range(r):
                        x = sum(
                            (path.L[2 * i + k][j] % (1 << b)) << (8 * h + 4 * k)
                            for k in range(2)
                        )
                        if h and g[h - 1] // 8 == i:
                            e = g[h - 1]
                            x ^= (path.L[e % 4][j] % (1 << b)) << (
                                8 * (h - 1) + 4 * ((e // 4) & 1)
                            )
                        mat.append(x)
            return p.rank(mat)

        for n in (1, 2):
            odd = 0
            for z in product(range(16), repeat=n):
                s = 0
                A = B = 8
                for e in z:
                    s, a, b = d["graph"][s][e]
                    A += a
                    B += b
                for k, v in ((5, A), (10, B)):
                    g = [e ^ k for e in z]
                    self.assertEqual(
                        v, direct(3, 4, g) + direct(4, 3, g) - direct(3, 3, g)
                    )
                odd += (A + B) % 2
            self.assertEqual(d["odd"][n - 1], odd)

    def test_signed_recurrence(self):
        G = path.run()["graph"]
        v = [1] * len(G)
        w = []
        for _ in range(len(G) + 3):
            w.append(v[0])
            v = [sum((-1) ** ((a + b) % 2) * v[j] for j, a, b in row) for row in G]
        self.assertEqual(w[:3], [1, 0, -16])
        self.assertEqual(w[3:], [-64 * x for x in w[:-3]])

    def test_subtraction(self):
        # Independent rank subtraction. Check every nonzero binary term on
        # the first required label. No generalized inverses or slack logic.
        from composition.fiftynine.addressjets import old

        d = old(59, "countspace")["search"][1]["kept"]

        def image(q):
            a = [(q >> (2 * i) & 3) << (2 * j) for j in range(3) for i in range(2)]
            if q >> 3 & 1:
                a[2] ^= 1
            return a

        target = {q: image(q) for q in range(1, 16)}

        def wedge(q, s, u, v):
            # Build each short label after subtracting the specified term.
            f = c.part(3, q)[0]
            m = []
            for b in range(6):
                col = [0, 0, 0]
                for a in range(6):
                    i = (
                        (1 << (2 * (a % 2) + b % 2))
                        if a // 2 == b // 2
                        else 8 * int((a, b) == (2, 0))
                    )
                    if u >> a & 1 and v >> b & 1:
                        i ^= s
                    for j, z in enumerate(f(i)):
                        col[j] |= z << (3 * a)
                m.extend(col)
            return p.rank(m)

        for mask, gap, witnesses, joint in d:
            s = next(i for i, n in enumerate(mask, 1) if n)
            active = [q for q in target if (q & s).bit_count() % 2]
            k = {
                q: sum(n for i, n in enumerate(mask, 1) if (q & i).bit_count() % 2) - 1
                for q in active
            }
            checks = sorted(q for q in active if k[q] <= 5)
            checks.sort(key=lambda q: k[q])
            for u, v in product(range(1, 64), repeat=2):
                if any(
                    p.rank(
                        [x ^ (v if u >> j & 1 else 0) for j, x in enumerate(target[q])]
                    )
                    > k[q]
                    for q in checks
                ):
                    continue
                self.assertTrue(
                    any(
                        wedge(q, s, u, v) > 18 - 2 * mask[q - 1]
                        for q in target
                        if s != q and mask[q - 1]
                    )
                )

    def test_external_kernel(self):
        # Duality on the four-chain plus m two-chains.
        for m in (1, 2):
            h = 1 << m
            low = [
                sum(1 << (2 * i + 4) for i in range(m) if x >> i & 1) for x in range(h)
            ]
            count = 0
            for v, w, r, s in product(range(h), repeat=4):
                if not v or not r:
                    continue
                for a, b, g, d in product(range(2), repeat=4):
                    K = [2 ^ a ^ low[v], 4 ^ b ^ low[w]]
                    Y = [4 ^ (g << 3) ^ (low[r] << 1), 2 ^ (d << 3) ^ (low[s] << 1)]
                    if all(
                        (y & (x ^ (x << 1))).bit_count() % 2 == 0 for x in K for y in Y
                    ):
                        count += 1
                        self.assertTrue((r & v).bit_count() % 2)
                        self.assertEqual(p.rank([*K, 1, 2]), 4)
                        self.assertEqual(p.rank([*Y, 4, 8]), 4)
            self.assertEqual(count, (h - 1) * h**3)

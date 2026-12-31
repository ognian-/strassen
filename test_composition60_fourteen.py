"""Independent finite controls for the erased-address reduction."""

from collections import Counter
from itertools import combinations, product
from math import comb
from unittest import TestCase

from composition.fiftyseven.rightsets import read as archive
from composition.sixty import fourteen_bounds as bd
from composition.sixty import fourteen_faces as geo
from composition.sixty import fourteen_pivots as pivots


def covered(faces):
    # Enumerate distinct restrictions by forgetting fixed literals one at a time.
    seen = set()
    for mask, tag in faces:
        u = mask
        while True:
            seen.add(u + (tag & u) * 16384)
            if not u:
                break
            u = (u - 1) & mask
    return seen


class Erased(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = archive("fourteen", 60)
        cls.results = {v["mode"]: v for v in cls.data["layouts"]}

    def test_corner_face_bound(self):
        for n in range(1, 4):
            W = [[0] * (2**n + 1) for _ in range(n + 1)]
            for k in range(n + 1):
                for i in range(1 << n):
                    w = i.bit_count()
                    W[k][i + 1] = W[k][i] + (comb(w, k) if w >= k else 0)
            byk = [[] for _ in W]
            for f in product(range(3), repeat=n):
                cell = sum(
                    1 << v
                    for v in range(1 << n)
                    if all(j == 2 or j == v >> i & 1 for i, j in enumerate(f))
                )
                byk[f.count(2)].append(cell)
            for x in range(1 << (1 << n)):
                for k, L in enumerate(byk):
                    count = sum(z & x == z for z in L)
                    self.assertLessEqual(count, W[k][x.bit_count()])
                    if not x & (x + 1):
                        self.assertEqual(count, W[k][x.bit_count()])
        for n in range(1, 7):
            w = [j.bit_count() for j in range(1 << n)]
            for b in range(1, 1 << (n - 1)):
                target = sorted(1 + j for j in w[:b])
                for a in range(b, len(w) - b + 1):
                    self.assertTrue(
                        all(
                            x <= y
                            for x, y in zip(target, sorted(w[a : a + b]), strict=True)
                        )
                    )

    def test_all_hall_intervals(self):
        def B(n, k):
            return sum(comb(n, j) for j in range(k + 1))

        for case in self.data["geometry"]["hall"]:
            n = case["n"]
            if n == 23:
                self.assertEqual(case["misses"], [13, 20, 21])
                continue
            d = n.bit_length()
            budget = case["seats"]
            U = case["local"]
            for i, (k, mode, a, b) in enumerate(case["intervals"]):
                for j, expected in [(i, a), (i + 1, b)]:
                    # Count directly by number of free positions in a base subcube.
                    hits = sum(
                        comb(j, t) * B(n - j, k - t) * (1 << (j - t))
                        for t in range(min(k, j) + 1)
                    )
                    if mode == "global":
                        removed = min(3**n - (budget << n), B(n - d, k - d) << n)
                    else:
                        removed = 0
                        for z in range(d, k + 1):
                            v = U[z - d]
                            if z < k:
                                removed += v * (
                                    B(n - z, k - z) - B(n - z - 1, k - z - 1)
                                )
                            else:
                                removed += v
                        removed <<= j
                    self.assertEqual(hits - removed - (budget << j), expected)
                    self.assertGreaterEqual(expected, 0)

    def test_pressure(self):
        x = self.data["geometry"]["pressure"]
        self.assertEqual(x["m4"][0], [2300, 1613])
        self.assertEqual(x["at_2300"], [9924, 10032, 10051])
        self.assertEqual(x["quadratic"], [[13, 56], [14, 161]])
        self.assertEqual(x["one_axis"], 2447)
        for t in range(1613):
            self.assertLess(176 * t + 46 * (2300 - t) - bd.excess(t), 313088)
        H = x["contact"]
        for v in range(2, 17):
            self.assertEqual(H[v], sum(i.bit_count() for i in range(v)))
            if 15 * v - 2 * H[v] <= 128:
                self.assertLessEqual(H[v] * 7, 12 * (v - 1))
        A = x["sharp"]
        occ = Counter(y ^ a for y in A for a in geo.BITS)
        self.assertEqual(Counter(occ.values()), {1: 72, 2: 24})
        self.assertEqual(
            sum((y ^ z).bit_count() == 2 for y, z in combinations(A, 2)), 12
        )

    def test_star_labels(self):
        P, Q = geo.design("triple")
        T = geo.install(P, Q)
        self.assertEqual(len(set(T.values())), 1 << 14)
        self.assertTrue(all(not w.bit_count() % 2 for w in T))
        used = Counter()
        for y, (m, t) in (P | Q).items():
            self.assertEqual(y.bit_count() % 2, 1)
            near = []
            for j in range(15):
                short = y ^ (1 << j)
                self.assertFalse(short.bit_count() % 2)
                self.assertEqual(T[short] & m, t)
                near.append(T[short])
                used[short] += 1
            self.assertEqual(len(set(near)), 15)
        self.assertEqual(max(used.values()), 2)
        self.assertEqual(used.total() - len(used), 2 * 7 * 384)
        self.assertEqual(len(covered((P | Q).values())), 340357)
        self.assertEqual(self.results["triple"]["clients"], 4534661)

    def test_quartet(self):
        D = self.data["geometry"]["alignment"]
        self.assertEqual(Counter(d for S, d, _ in D["quartets"]), {2: 56, 4: 14})
        self.assertEqual([v for m, v, c in D["alignments"] if not any(c)], [0, 1, 2])
        for S, d, _ in D["quartets"]:
            self.assertEqual(d == 4, not S[0] ^ S[1] ^ S[2] ^ S[3])
        # Each chosen syndrome has eight secondary addresses in every cluster.
        for verts in geo.classes().values():
            for s in range(3):
                names = [
                    sum(x << i for i, x in enumerate(geo.code(s, h))) for h in range(8)
                ]
                self.assertEqual(len(set(names)), 8)
                for h, y in enumerate(verts[1, s, h] for h in range(8)):
                    for j in range(1, 8):
                        v, b = geo.classify(y ^ (3 << (2 * j - 1)))
                        self.assertEqual(v, s ^ j)
                        indices, val = geo.read(v, b)
                        self.assertEqual(
                            [names[h] >> t & 1 for t in indices],
                            [val >> t & 1 for t in range(3)],
                        )

    def test_unions_and_cut(self):
        for row in self.results.values():
            self.assertEqual(sum(row["hulls"].values()), 1 << 14)
            for mode in ("installed", "all"):
                d = row[mode]
                self.assertEqual(sum(d["eligible"]), d["union"])
                self.assertEqual(sum(d["used"]), d["matched"])
                self.assertTrue(
                    all(a <= b for a, b in zip(d["used"], d["eligible"], strict=True))
                )
                h, q = d["cut"]
                self.assertEqual(d["matched"], 256 * (d["addresses"] - h) + q)
        self.assertEqual(self.results["parallel"]["all"]["union"], 3**10)
        self.assertEqual(self.results["disjoint"]["installed"]["matched"], 1024 * 256)
        self.assertEqual(self.results["copies"]["all"]["cut"], [15104, 393])
        self.assertEqual(self.results["triple"]["all"]["union"], 340357)

    def test_campaign_timing(self):
        proof = self.data["physical"]
        seq = archive("crossing", 57)
        q, z, h = seq["Q"], seq["Z"][0], seq["protected"]
        self.assertEqual(proof["start"], [0, 1, 3, 2])
        self.assertEqual(proof["directions"], [10, 3])
        self.assertEqual(proof["alt"], [4, 3, 1, 2, 10])
        self.assertEqual(z, h[:33])
        self.assertEqual([len(x) for x in [q, z, h]], [32, 33, 35])
        self.assertEqual(proof["recovery"][2][2], [[30, 30, 1]] * 35)

    def test_lost_pivot(self):
        R = archive("fourteen_pivots", 60)
        B = pivots.initial()
        self.assertEqual(len(covered(B)), 6872)
        A = None
        for i, (a, b, k, loss, gain, total) in enumerate(R["steps"]):
            m, t = B[a]
            M, v = B[b]
            self.assertEqual(m, M)
            self.assertEqual((t ^ v).bit_count(), 1)
            self.assertFalse(m >> k & 1)
            m = m ^ (v ^ t) ^ (1 << k)
            B[a], B[b] = (m, t & m), (m, (t & m) | (1 << k))
            if i >= R["cross"] - 1 and i <= R["cross"] + 1:
                G = covered(B)
                self.assertEqual(len(G), total)
                self.assertEqual(
                    {sum(1 for m, t in B if x & m == t) for x in range(2048)}, {1}
                )
                if A is not None:
                    self.assertEqual((len(A - G), len(G - A)), (loss, gain))
                if i == R["cross"] + 1:
                    self.assertEqual(len(A & G), 7098)
                A = G
        self.assertEqual(len(covered(B)), 7383)
        self.assertEqual(R["common_losses"], [31, 32, 33, 34, 35])

    def test_alert(self):
        from composition.sixty import fourteen_alert as alert

        data = archive("fourteen_alert", 60)
        for n, d, k, trigger, high, low in data["affine"]:
            self.assertLessEqual(d, high)
            if low is not None:
                self.assertGreater(d, low)
            self.assertEqual(trigger, n + 1 - k)
            if n == 14:
                self.assertEqual(trigger, 13)
        self.assertEqual(data["disjoint"]["opposite"], 649539)
        sec, records = alert.install()
        self.assertEqual(sec, [2, 87, 168, 253])
        self.assertEqual(len(records), 2560)
        self.assertEqual(
            Counter((a >> 8) for a, _ in records), dict.fromkeys(range(128), 20)
        )
        G = Counter(v ^ (1 << j) for v, _ in records for j in range(8))
        self.assertEqual(Counter(G.values()), {1: 12288, 2: 4096})
        self.assertEqual(data["seating"]["assigned"], 652057)
        self.assertEqual(sum(data["seating"]["used"][:6]), 0)
        self.assertTrue(all(x >= 0 for x in data["margins"]))
        # Reconstruct the binary words for both phases and each possible
        # single erasure. The receiver can determine which phase from the gap.
        T = set(range(8, 15))
        for first in (3, 19999, 23457):
            for seat in (0, 1, 128, 255):
                z = (first << 8) | seat
                bits = z << 1 | (z.bit_count() & 1)
                self.assertEqual(bits.bit_count() % 2, 0)
                for j in range(24):
                    w = bits & ~(1 << j)
                    self.assertEqual((w | (w.bit_count() % 2) << j), bits)
                    if 9 <= j < 17:
                        corner = first ^ (first.bit_count() % 2 << (j - 9))
                        self.assertFalse(corner.bit_count() % 2)
                even = first ^ ((first.bit_count() % 2) << 14)
                for j in T:
                    u = even & ~(1 << j)
                    self.assertEqual(u | (u.bit_count() % 2) << j, even)

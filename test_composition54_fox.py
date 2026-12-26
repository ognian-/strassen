"""Literal active order statistics at the new gain contacts."""

from collections import Counter
from itertools import pairwise
from unittest import TestCase

from gmpy2 import mpq as Q
from gmpy2 import mpz as Z

from composition.fiftyfour.common import old, past
from composition.fiftythree._fox import bank, dot


class TestGain(TestCase):
    def test_faces(self):
        K, A, _ = bank()
        z = past(54, "takeover")
        self.assertEqual(z["identities"], [18, 36, 104, 8])
        for k, key in [(1, "D"), (4, "P")]:
            p = z[key]
            self.assertEqual(p["sweep"]["segments"], 42 if k == 1 else 29)
            U = {d["id"]: tuple(map(Z, d["u"])) for d in p["contacts"]}
            for r in p["rows"]:
                j = r["row"]
                F = A[j]

                def row(u, F=F, k=k):
                    H = sorted([abs(dot(f, u)) for f in K], reverse=True)[k - 1]
                    return Q(abs(dot(F, u)), H), Q(
                        max(Z(0), u[1] - u[2]) * (-K[8][0]), H
                    )

                self.assertEqual(Q(r["zero"]) * row(U[r["events"][0][0]])[0], 1)
                for first, second in pairwise(r["events"]):
                    i, a, q, tied, seg = second
                    v, w = U[first[0]], U[i]
                    m, h = row(v)
                    n, l = row(w)
                    t = (m - n) / (l - h)
                    self.assertGreater(t, 0)
                    self.assertEqual(a, int(t * 10**18))
                    self.assertEqual(q, int(10**18 / (m + t * h)))
                    self.assertEqual(set(tied), {i, first[0]})
                    # Ordinary Euclidean midpoint, not the weight used by
                    # the stored chord split.
                    mid = tuple(x * w[0] + y * v[0] for x, y in zip(v, w, strict=True))
                    c, d = row(mid)
                    self.assertEqual((c + d * t == m + h * t), bool(seg[0][0]))
                    self.assertLessEqual(c + d * t, m + h * t)

    def test_bans(self):
        records = past(54, "gainbanks")
        self.assertEqual(len(records["ban_pairs"]), 667)
        self.assertEqual(records["audit"]["old_winners_with_repeats"], 2588383)
        f = old("foxfaces")
        M = {r["level"]: set(r["higher"]) for r in f["active"]}
        for B, k, L, _n in records["ban_pairs"]:
            self.assertEqual(M[k] - set(B), set(L))
        p = past(54, "takeover")
        for a in records["prices"]:
            self.assertEqual({v["lambda_at_one"][1] for v in a["upgrades"]}, {55})
            for v in a["upgrades"]:
                r = v["row"]
                self.assertGreater(v["gain"], v["first"])
                self.assertEqual(
                    Q(v["binding"]) * Q(a["price"]), Q(p["P"]["rows"][r]["zero"])
                )
                self.assertEqual(v["binding"], str(Q(v["binding"])))

    def test_both_policies(self):
        a = past(54, "gainchoice")
        self.assertEqual(
            [(i, j) for i, j, h in a["normalized"] if len(h) == 3], [(23, 35)]
        )
        self.assertEqual(
            [(i, j) for i, j, h in a["physical"] if len(h) == 3], [(15, 23)]
        )
        self.assertEqual(Counter(k for k, _, _, _ in a["controls"]), {1: 4, 4: 4})
        self.assertEqual(sum(r[2] for r in a["ages"]), 667)

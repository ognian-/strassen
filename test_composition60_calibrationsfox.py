"""Verify the high contacts and run the actual shared repairs on all list masks."""

import unittest

from composition.sixty.calibrationsgain import Q, bank, dot, order, past
from composition.sixty.calibrationsprograms import I, J, code, decode, registers


class HighGain(unittest.TestCase):
    def test_vertex(self):
        d = past(60, "calibrationsgain")
        K, A, B = bank()
        self.assertEqual(len(B), 104)
        cert = d["ceiling"]
        q = Q(cert["q"])
        w = tuple(map(int, cert["point"]))
        self.assertEqual(order(w, 4), q * order(w, 1))
        self.assertTrue(all(abs(dot(i, w)) < order(w, 4) for i in A))
        for j, r, ratio, V, many, weak in cert["threshold"]:
            w = tuple(map(int, V))
            u = order(w, 1)
            self.assertEqual(abs(dot(A[j], w)), Q(r) * u)
            self.assertEqual(len(weak), 104)
            self.assertFalse(many)
            self.assertEqual(sum(abs(dot(x, w)) > q * u for x in K), 4)
            self.assertTrue(all(abs(dot(i, w)) < q * u for i in A))
            if j == 23:
                self.assertEqual(Q(r) * Q(ratio), q)
                self.assertTrue(19 < Q(ratio) < 20)
            else:
                self.assertIsNone(ratio)
                self.assertEqual(Q(r), 0)
        new, reverse = d["arcs"]
        for M in [new, reverse]:
            z = Q(0)
            last = Q(M["C"])
            for left, right, m, c, _ in M["N"]:
                self.assertEqual(Q(left), z)
                self.assertEqual(Q(m) * z + Q(c), last)
                self.assertGreaterEqual(Q(m), 0)
                z = Q(right)
                last = Q(m) * z + Q(c)
            self.assertEqual(z, 1)
            self.assertEqual(last, Q((new if M is reverse else reverse)["M"]))
        self.assertTrue(38 < 1 / (q * Q(new["M"])) < 39)
        self.assertEqual(
            [u[-1] for u in new["N"]], [[-1, -1], [68, 40], [40, 27], [27, 27]]
        )

    def test_receipts(self):
        R, T = registers()
        a, b, c = (R[j] >> 2 for j in (J, I, 0))
        data = past(60, "calibrationsprograms")
        for tag, z, gains in [
            ("A", a > b, [2775, 4, 2775, 0]),
            ("C", c > a, [1119, 0, 1027, 0]),
        ]:
            self.check_one(tag, z, gains, T, data[tag])

    def check_one(self, tag, z, gains, T, D):
        A = past(58, "calibrations_poles")[tag]
        self.assertEqual(sum(n for _, n in D["prices"]), A["total"])
        self.assertEqual(sum(k[1] * m for k, m, _ in A["plans"]), D["visits"])
        self.assertEqual(
            [sum(m for score, m, _ in D["gains"] if score[j]) for j in range(4)], gains
        )

        def walk(word, docs):
            tree, tail = decode(word)
            self.assertFalse(tail)
            visited = []

            def run(t, X, Y, P, clean):
                if type(t) is int:
                    self.assertFalse(X if t else Y)
                    return
                self.assertLess(len(P), 4)
                j, U, V = t
                A = T[j][P.count(j)]
                path = P + [j]
                if clean:
                    page = docs.get(len(visited))
                    visited.append(((X | Y).bit_count(), bool(page)))
                    if page:
                        read, tail = decode(page)
                        self.assertFalse(tail)
                        run(read, X, Y, path, False)
                run(U, X & ~A, Y & ~A, path, clean)
                run(V, X & A, Y & A, path, clean)

            run(tree, code(~z), code(z), [], True)
            return (
                sum(n for n, v in visited),
                sum(n for n, v in visited if v),
                len(visited),
            )

        for word, u, v, D0, H0, tied, bill, docs in [w for k, m, w in D["gains"]] + [
            w for _, w in D["front"]
        ]:
            a, b, n = walk(word, dict(docs))
            self.assertEqual((a, b), (u, v))
            B = {w for k, w in docs}
            self.assertEqual(
                bill, sum(map(len, B)) + n * len(B).bit_length() + n.bit_length()
            )
            self.assertLessEqual(bill, tied)
            self.assertLessEqual(tied, H0)
            self.assertEqual(min(tied, D0 + n), min(bill, D0 + n))

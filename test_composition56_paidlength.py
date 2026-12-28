"""Independently traverse all damaged paths and check the receiver."""

import json
import unittest

from composition.campaign56 import ARCHIVE
from composition.fiftyfive.stopaddress import games
from composition.fiftythree.queries import outcome


def check_game(case, A, V):
    T = case["tree"]
    paths = []
    pending = [(0, x, 0, False, outcome(R, (0, 1), "pick")) for w, x, R in V]
    while pending:
        i, x, d, used, F = pending.pop()
        k, z, o = T[i]
        if k == -1:
            assert tuple(A[z]) in F
            paths.append((i, d, used, z))
            continue
        assert k < 28 or k == 28 and len(A) == 9
        y = x >> k & 1
        pending.append(((z, o)[y], x, d + 1, used, F))
        if not used:
            pending.append(((o, z)[y], x, d + 1, True, F))
    honest = {i for i, d, u, j in paths if not u}
    for b, (H, protected, spent), summary in case["books"]:
        H = dict(H)
        assert len(H) == len(set(H.values()))
        assert b < 0 or max(H.values()) < 2**b
        width, labels = {}, {}
        peak = total = 0
        for i, d, u, j in paths:
            l, w = (protected if i in honest else spent)[j]
            assert 0 <= w < 1 << l
            h = H[l]
            peak = max(peak, d + l)
            poss = {(h, w)}
            if not u:
                poss |= {(h ^ 2**k, w) for k in range(b)}
                poss |= {(h, w ^ 2**k) for k in range(l)}
            total += len(poss)
            for x, y in poss:
                assert width.setdefault(x, l) == l
                assert labels.setdefault((x, y), j) == j
        assert peak == case["bill"] and summary[:3] == [peak, len(labels), total]
        assert summary[3] == 1


class TestPaidLength(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ARCHIVE / "paidlength.json").read_text())

    def test_book(self):
        for row, (shape, A, V, T) in zip(self.data, list(games())[2:], strict=True):
            self.assertEqual(row["decisions"], A)
            self.assertEqual(row["shape"], shape)
            for case in row["cases"]:
                check_game(case, A, V)

    def test_flat_and_thresholds(self):
        small, named = self.data
        self.assertEqual(
            [x["old"] for x in self.data], [[11, 10, 8, 8], [16, 14, 13, 13]]
        )
        self.assertEqual(
            [x["reliable"] for x in self.data], [[11, 9, 7], [16, 13, 12, 11]]
        )

        def best(row, n, d=1):
            t = [a * d + n * b for b, a in enumerate(row)]
            return [j for j, x in enumerate(t) if x == min(t)]

        self.assertEqual(best(small["noisy"], 2, 3), [2, 5])
        self.assertEqual(best(named["noisy"], 1), [0, 2, 3, 4, 5])
        self.assertEqual(best(named["reliable"], 3), [0, 1])
        self.assertEqual(len(named["fronts"]), 6)
        self.assertEqual(len(small["cuts"]), 5)


if __name__ == "__main__":
    unittest.main()

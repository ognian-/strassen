"""Literal dates, wrong reports, displaced origins and reversible mask tests."""

import json
import unittest
from itertools import combinations, product

from composition.fiftyseven import nivenclock as c
from composition.fiftyseven import nivencost as cost
from composition.fiftyseven import niventhree as three
from composition.fiftyseven import nivenwalk as w
from composition.lvii_pilot import niven as n


def data(name):
    return json.loads((n.ROOT / "artifacts/campaign57" / (name + ".json")).read_text())


class NivenWalk(unittest.TestCase):
    def test_calendar(self):
        for j in range(1, 25):
            for r, p, k in w.step(j, 0)[1:]:
                v = [
                    w.P.read(k, a * j * (5 if u and k == 55 else 1))
                    for u in range(2)
                    for a in w.STARTS
                ]
                for i, t in enumerate(v):
                    self.assertEqual(((i & r).bit_count() & 1), int(t != v[0]))
                    self.assertTrue(
                        all(
                            (a - b) % 2 ** (p - 1) == 0
                            for a, b in zip(t, v[0], strict=True)
                        )
                    )
        self.assertEqual(w.inclusion()[1], [[32, 32], [0, 32], [0, 16], [0, 8]])

    def test_deadlines(self):
        d = data("nivenwalk")["routes"]
        for loss in (0, 1):
            cells, _ = w.optimal(1, loss)
            for cell in cells:
                for goal in w.GOALS.values():
                    pts = [v for k, v in cell.items() if w.result(k, goal, loss)]
                    if pts:
                        self.assertEqual(min(pts)[1], min(v[1] for v in pts))
        Q = dict(d[1]["deadlines"])[9]
        self.assertEqual([x[1] for x in Q], [4, 6, 4, 0])
        b = data("nivenjoint")[4][-1]
        self.assertEqual([p[:2] for p in b], [[0, 0], [1, 1], [7, 4], [9, 8]])

    def test_wrong_reading(self):
        # Disjoint radius-one binary balls of answers in each client.
        x = three.predict(3, 0)
        self.assertEqual(x[-1], [4, 8, 4, 0])
        cells, _ = w.optimal(0, 2, 15)
        for g in w.GOALS.values():
            path = min(v for k, v in cells[-1].items() if w.result(k, g, 2))[-1]
            answers = {}
            for i in range(8):
                out = tuple((r & i).bit_count() % 2 for r in path if r)
                for j in range(-1, len(out)):
                    word = tuple(b ^ (k == j) for k, b in enumerate(out))
                    self.assertEqual(answers.setdefault(word, i & g), i & g)

    def test_real_chart(self):
        # Compare the real quartic chart with a direct calculation at X^30=1.
        for k, a in product((21, 22), range(30)):
            v = [0] * 30
            for j, t in n.square(k):
                v[j * a % 30] += t
            q = [0] * 30
            for i, t in enumerate(c.base()[k][c.mirror(30, a)]):
                for w0 in product((1, -1), repeat=i):
                    q[sum(w0) % 30] += t
            self.assertEqual(
                n.divmod_monic(v, n.cyclo(30))[1], n.divmod_monic(q, n.cyclo(30))[1]
            )

    def test_all_masks(self):
        seen = data("nivenclock")
        self.assertEqual((len(seen), sum(x[1] for x in seen)), (39, 255))
        early = [(A, m) for A, m, _, z in seen if z[2][1]["front"][0][0] == 3]
        self.assertEqual(early, [([1, 7, 11, 19, 23, 29], 4)])
        self.assertEqual(set(c.U) - set(early[0][0]), {13, 17})
        self.assertEqual(seen[-1][-1][2][0]["front"], [[10, [3, 5, 10]]])
        for _, _, _, S in seen:
            for a in S:
                for loss, d in enumerate(a):
                    bound = (1 << (d["front"][0][0] - 1)) - 1
                    self.assertEqual((d["hits"] & bound).bit_count(), loss)

    def test_multicover(self):
        for S in ((3, 6, 5), (11, 13, 7, 12, 14), (3, 3, 7)):
            core = cost.timetable(S, S[1:], 1)
            for t, loss in product(range(1, 7), (0, 1)):
                expected = next(
                    (
                        r
                        for r in range(t + 1)
                        for q in combinations(range(t), r)
                        if all(sum((u >> j) & 1 for j in q) > loss for u in core)
                    ),
                    None,
                )
                v = cost.compress(core, t, loss)
                self.assertEqual(expected, None if v is None else len(v))


class ShiftedMasks(unittest.TestCase):
    def test_calendar_changes(self):
        from composition.fiftyseven import nivenshift as ns

        fixed = data("nivencost")
        diff = [0, 0]
        for _, k, _, _, _, s in fixed:
            small = [[(j, len(p)) for j, p in v] for l, a, v in s]
            self.assertEqual(small[3], small[4])
            self.assertLessEqual(max(j for y in small for j, _ in y), 30)
            diff[0] += k * (small[0] != small[1])
            diff[1] += k * (small[2] != small[3])
        self.assertEqual(diff, [42, 45])
        table = data("nivenshift")
        self.assertEqual([p[0][0] for l, t, p in table["front"]], [2, 2, 2, 7, 6, 4])
        for l, t, p in table["front"]:
            for _fee, _gates, _masks, _changes, _labels, marks, steps in p:
                self.assertEqual(marks, 0)
                for to_skip in combinations(range(len(steps)), l):
                    v = ns.ALL
                    for i, (j, mask) in enumerate(steps):
                        if i not in to_skip:
                            v &= ns.conflict(j, tuple(mask))
                    self.assertFalse(v)

    def test_positions(self):
        from composition.fiftyseven.nivenpositions import bound, equality, small

        S, _, _ = equality()
        self.assertEqual(len(S), 240)
        self.assertEqual([bound(k) for k in range(1, 6)], [1, 1, 2, 2, 3])
        for N in range(1, 95):
            q, r = divmod(N, 30)
            scores = [len(a) * q + sum(j in a for j in small(r)) for a in S]
            self.assertEqual(max(scores), bound(N))
            self.assertEqual(bound(N + 30), bound(N) + 11)
        diff = data("nivenpositions")["pairs"]
        self.assertEqual([i for i, u in enumerate(diff) if not u], [3, 9, 21, 27])

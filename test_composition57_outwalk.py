from functools import reduce
from itertools import product
from unittest import TestCase

from composition.fiftyseven import outwalk as o
from composition.fortyseven.common import past


def facets(calendar, cut, restrict=(1 << 64) - 1):
    seen = {m & restrict for m, t in calendar if t >= cut}
    return {
        u
        for u in seen
        if u.bit_count() > 1 and not any(u != v and u & v == u for v in seen)
    }


class Reversible(TestCase):
    def test_artifacts(self):
        a, b = past(57, "outwalk")
        P, pairs, words, _ = o.jobs()
        for row, W in zip([a, b], words, strict=True):
            self.assertEqual(len(row["words"]), 64)
            self.assertEqual(row["missing"], [722459])
            sched = row["timing"]
            self.assertEqual(
                o.obstructions(sched["appointments"], sched["sets"])["higher"],
                sched["higher"],
            )
            for x, i, path in row["words"]:
                k = W[i][0]
                walk = [o.decode(pairs, k, r) for r in path + [-r for r in path[::-1]]]
                trial = W[:i] + walk + W[i:]
                self.assertFalse(o.s.ledger(trial))
                self.assertEqual(
                    o.s.history(*P, trial, {i: i + len(walk)})["terminal"],
                    o.s.history(*P, W)["terminal"],
                )
            for cut in {t for m, t in sched["sets"]}:
                pending = facets(sched["sets"], cut)
                while pending:
                    component = {pending.pop()}
                    while more := {m for m in pending if any(m & k for k in component)}:
                        component.update(more)
                        pending -= more
                    if not reduce(int.__and__, component):
                        self.assertEqual(
                            sorted(
                                sum(bool(u & v) for v in component) - 1
                                for u in component
                            ),
                            [1, 1, 2],
                        )
        for row, p, q, r in [(a, 27, 121, 3), (b, 75, 4, 2)]:
            timing = row["timing"]
            self.assertEqual(timing["all"], [p, p])
            self.assertEqual(len(timing["pair_delays"]), q)
            self.assertEqual(timing["arity"], r)

    def test_residual(self):
        a = past(57, "outwalk")[0]["timing"]
        blocks = [[2278939], [2672131, 2672155], [689683, 2672144, 2835987]]
        bits = {x: 1 << i for i, (x, _, _) in enumerate(a["appointments"])}
        expected = sorted([43, 42, *sorted(group)] for group in product(*blocks))
        self.assertEqual(a["higher"], expected)
        groups = {sum(bits[x] for x in b) for b in blocks}
        all6 = sum(groups)
        f = a["sets"]
        self.assertEqual(facets(f, 42, all6), {all6})
        self.assertEqual(facets(f, 43, all6), {all6 ^ u for u in groups})
        self.assertEqual(facets(f, 44, all6), {u for u in groups if u.bit_count() > 1})
        self.assertEqual(reduce(int.__and__, facets(f, 43)), bits[575036])

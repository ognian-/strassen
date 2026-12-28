"""Count writes independently of dominance and compressed path derivatives."""

import unittest
from collections import Counter

from composition.fiftysix import registerfee as q
from composition.fortyseven.common import past


def dates(program, state):
    # A pure traversal over instructions with branch multiplicities from the paid counts.
    words = iter(program)

    def visit(indices, d):
        a = next(words)
        if a == 0:
            return set(), [(0, 0)]
        if a == -2:
            children = [visit(indices, d) for _ in range(2)]
        else:
            group = {}
            x = (a % 4096) // 4
            for i in indices:
                group.setdefault((state[i] & x).bit_count(), []).append(i)
            children = [visit(group[g], d + 1) for g in sorted(group)]
        slot = a // 4096 if a >= 0 else 0
        requests = set.union(*(s for s, p in children))
        if slot:
            requests.add(slot)
        if a > 0 and d == 2:
            assert not ({1, 2} <= requests)
        # Disclosure can intervene before choosing a write. Ignore its nodes.
        early = int(a > 0 and d in (1, 2) and d in requests)
        late = int(slot == 3)
        return requests, [(u + early, v + late) for _, p in children for u, v in p]

    r = visit(range(len(state)), 0)
    assert next(words, None) is None
    return r


class Costs(unittest.TestCase):
    def test_activation(self):
        game, _ = q.source()
        state = game[0][0]
        previous = past(55, "receipts")["rules"]
        for k, row in past(56, "registerfee")["rules"].items():
            seen = Counter()
            for a, e, f, V, W in row:
                if k != "drop":
                    W = previous[k]["plans"][W][-1]
                if f in seen:
                    continue
                seen[f] += 1
                required, hist = dates(W, state)
                self.assertEqual(sum(4 << slot for slot in required), f & 56)
                self.assertEqual(max(u for u, v in hist), max(r[-2] for r in V))
                self.assertEqual(max(v for u, v in hist), max(r[-1] for r in V))

    def test_schedule(self):
        self.assertIsNone(q.register(24, 2))
        self.assertEqual(q.register(24, 2, False), 24)
        self.assertEqual(q.register(40, 3), 104)
        self.assertEqual(q.register(24, 3), 216)
        self.assertEqual([q.writebit(24, d) for d in range(1, 5)], [0, 1, 1, 0])

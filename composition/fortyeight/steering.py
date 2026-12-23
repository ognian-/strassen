"""Audit the cached top two against the full independent scan."""

from collections import Counter

from ..fortyfive.steering import generate


class Track:
    def __init__(self):
        self.log = Counter()

    def start(self, plan, order):

        self.dirty = set()
        self.prev = None
        self.tree = {}

    def swap(self, i, a):
        self.log["writes"] += 1
        self.dirty.add(i + 1)

    def check(self, ref):
        self.log["direct"] += len(ref)
        if self.prev is None:
            self.prev = list(ref)
            self.log["refresh"] += len(ref)
        else:
            # At a cut between adjacent swaps only this cut's live set can change.
            for j in self.dirty:
                self.prev[j] = ref[j]
            self.log["refresh"] += len(self.dirty)
        assert self.prev == ref

        N = 1 << (len(ref) - 1).bit_length()
        update = self.dirty if self.tree else range(len(ref))
        touched = set()
        for i in update:
            h = i + N
            self.tree[h] = [(ref[i][0], -i)]
            while h > 1:
                h //= 2
                touched.add(h)
        for h in sorted(touched, reverse=True):
            self.tree[h] = sorted(
                self.tree.get(h * 2, []) + self.tree.get(h * 2 + 1, []), reverse=True
            )[:2]
        self.log["ancestors"] += len(touched)
        assert (
            self.tree[1]
            == sorted(((x[0], -i) for i, x in enumerate(ref)), reverse=True)[:2]
        )
        self.dirty.clear()
        self.log["checks"] += 1


def run(times, inputs):
    out = []
    for m in (1, 5, 43):
        t = Track()
        generate(47, m, t)
        out.append([m, dict(t.log)])
    return out

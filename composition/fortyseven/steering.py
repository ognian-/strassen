"""Audit the single cached maximum against the full independent scan."""

from collections import Counter

from ..fortyfive.steering import generate


class Track:
    def __init__(self):
        self.log = Counter()

    def start(self, plan, order):
        self.peak = None

    def swap(self, i, a):
        self.log["swaps"] += 1
        if self.peak == i + 1:
            self.peak = None
            self.log["cross"] += 1

    def check(self, ref):
        k = max(range(len(ref)), key=lambda i: ref[i][0])
        if self.peak is None:
            self.log["scans"] += 1
            self.log["operands"] += 2 * len(ref)
            self.peak = k
            self.entry = ref[k]
        else:
            assert ref[self.peak] == self.entry
            self.log["stale"] += int(self.peak != k)
            self.log["wrong_value"] += int(ref[k] != self.entry)
            self.log["changed_action"] += int((ref[k][1] >= 4) != (self.entry[1] >= 4))
        self.log["checks"] += 1


def run(times, inputs):
    out = []
    for m in (1, 5, 43):
        t = Track()
        generate(47, m, t)
        out.append([m, dict(t.log)])
    return out

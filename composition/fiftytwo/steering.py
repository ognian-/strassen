"""Stop dirty tracking after certified saturation. Reenter via charged full rebuild."""

from heapq import nlargest

from ..fortyeight.steering import Track, generate


class Saturated(Track):
    def start(self, plan, order):
        super().start(plan, order)
        self.count = 0
        self.saturated = False

    def swap(self, i, a):
        self.count += 1
        if self.saturated:
            self.log["writes"] += 1
            self.log["skipped"] += 1
            return
        super().swap(i, a)

    def check(self, ref):
        self.log["inspect"] += 1
        n = len(ref)
        new = self.count
        self.count = 0
        if self.saturated and new * 12 <= n:
            self.log["reentry"] += 1
            self.saturated = False
            self.tree = {}
            self.prev = None
        if self.tree and not self.saturated:
            m = 1 << (n - 1).bit_length()
            # At least k-1 internal vertices support k marked leaves.
            k = len(self.dirty)
            self.saturated = 2 * k - 1 >= n
            if not self.saturated and k * m.bit_length() >= n:
                visited = set()
                for j in sorted(self.dirty):
                    h = m + j
                    while h > 1:
                        h //= 2
                        self.log["book"] += 1
                        if h in visited:
                            break
                        visited.add(h)
                    if len(visited) + k >= n:
                        self.saturated = True
                        break
            if self.saturated:
                self.log["enter"] += 1
                self.dirty.clear()
        if self.saturated:
            self.log["direct"] += n
            self.log["fallback"] += n
            self.log["checks"] += 1
            winners = nlargest(2, ((x[0], -i) for i, x in enumerate(ref)))
            assert (
                winners
                == sorted(((x[0], -i) for i, x in enumerate(ref)), reverse=True)[:2]
            )
        else:
            super().check(ref)


def run(times, inputs):
    logs = []
    for stride in [1, 5, 43, 12]:
        h = Saturated()
        generate(47, stride, h)
        logs.append([stride, dict(h.log)])

    class Mixed:
        date = 0

        def __index__(self):
            w = (43, 1)[(self.date // 20) % 2]
            self.date += 1
            return w

    h = Saturated()
    generate(47, Mixed(), h)
    assert h.log["reentry"] > 0
    logs.append(["alternating", dict(h.log)])
    return logs

"""Switch only when the pending tree update would exceed the full scan."""

from heapq import nlargest

from ..fortyeight.steering import Track, generate


class Hybrid(Track):
    def start(self, plan, order):
        super().start(plan, order)
        self.front = set()
        self.width = 0

    def swap(self, i, a):
        super().swap(i, a)
        self.log["admission"] += 1
        if self.width:
            j = self.width + i + 1
            while j > 1:
                j //= 2
                self.log["book"] += 1
                if j in self.front:
                    break
                self.front.add(j)

    def check(self, ref):
        self.log["switch"] += 1
        n = 1 << (len(ref) - 1).bit_length()
        touched = self.front
        self.width = n
        self.log["inspect"] += 1
        if self.tree and len(touched) + len(self.dirty) >= len(ref):
            self.log["fallback"] += len(ref)
            self.log["checks"] += 1
            self.log["direct"] += len(ref)
            # Scan the same two largest values in the reference tie order.
            # Pending writes remain dirty until the next actual tree refresh.
            winners = nlargest(2, ((x[0], -i) for i, x in enumerate(ref)))
            assert (
                winners
                == sorted(((x[0], -i) for i, x in enumerate(ref)), reverse=True)[:2]
            )
            return
        super().check(ref)
        self.front.clear()


def run(times, inputs):
    out = []
    for m in (1, 5, 43):
        h = Hybrid()
        generate(47, m, h)
        out.append([m, dict(h.log)])
    return out

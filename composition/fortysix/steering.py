"""Acquire the profile only if the held-out count threshold passes."""

from collections import Counter

from ..fortyfive.steering import generate


class Profile:
    """Maintain the original gate names across a stream of adjacent swaps."""

    def __init__(self):
        self.bills = Counter()

    def before(self, gate, tail):
        _, x, y = self.ops[gate - 19]
        count = tail.copy()
        count.pop(gate, None)
        count.update({abs(x), abs(y)})
        return count

    def start(self, plan, order):
        self.ops = plan["ops"]
        self.bills["initial_operand_reads"] += 2 * len(order)
        self.counts = [Counter(map(abs, plan["outputs"]))]
        for i in reversed(order):
            self.counts.append(self.before(i, self.counts[-1]))
        self.counts.reverse()

    def swap(self, i, a):
        # The suffix after both gates and the prefix before both stay fixed.
        self.counts[i + 1] = self.before(a, self.counts[i + 2])
        self.bills["updates"] += 1
        self.bills["updated_operand_reads"] += 2

    def check(self, ref):
        assert [(len(t), len(set(t.values()))) for t in self.counts[:-1]] == ref
        self.bills["checked"] += 1


def run(times, inputs):
    monitor = Profile()
    rows, cost = generate(46, 43, monitor)
    out = []
    for tag, key, g in rows:
        n = len(g)
        best = min(g)[0]
        direct = 64 * (g[0][0] - best)
        paid = 64 * (min(g, key=lambda r: r[1])[0] - best) + n
        peak = key[0]
        # Full scan inspects two operands per gate. The other price reads
        # the supplied peak profile. Maintaining it would cost extra.
        pick = n >= 16 and g[0][-1] >= 4
        out.append(
            [
                tag,
                key,
                n,
                direct,
                paid,
                pick,
                1 + (paid if pick else direct) + int(n >= 16) * 2 * key[1],
                1 + (paid if pick else direct) + int(n >= 16) * peak,
            ]
        )
    return dict(rows=out, profile_entries=cost, maintenance=dict(monitor.bills))

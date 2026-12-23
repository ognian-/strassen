from ..thirtythree import eml


def fixed(g, data):
    epochs = []
    for (_, start, _, old), (_, end, _, new) in zip(g.events, g.events[1:]):
        if sum(x != y for x, y in zip(old, new)) != 15:
            continue
        last = {x: start for x in old if x is not None}
        assert len(last) == len(set(old) - {None})
        for i, (x, y) in enumerate(g.code[start:end], start + 1):
            if x >= 0:
                for q in (x, y):
                    if q in last:
                        last[q] = i
        demands = {}
        for i in range(start + 1, end + 1):
            mask = sum(1 << j for j, x in enumerate(old) if x in last and last[x] < i)
            demands[mask] = max(demands.get(mask, 0), data["trace"][i])
        epochs.append((old, demands, last, start, end))

    from collections import Counter

    rows = []
    for old, D, last, start, end in epochs:
        for x in sorted(last):
            reads = [
                i
                for i in range(start + 1, end + 1)
                if g.code[i - 1][0] >= 0 and x in g.code[i - 1]
            ]
            if not reads or end >= len(g.code):
                continue
            # A consumer asks for the old version again just after the boundary.
            reads.append(min(len(g.code), end + 3))
            for cut in (end,):
                if not any(t <= cut for t in reads):
                    continue
                if not any(t > cut for t in reads):
                    continue
                # The consumer reads before releasing the copy and writes
                # a separate one-step result. Compare both lifetimes.
                first, last = reads[0], reads[-1]
                trace = data["trace"]
                high = max(trace[first:last])
                with_copy = max(high + 1, trace[last] + 2)
                with_latch = max(high, trace[last] + 1)
                # If first was the only original read, its released slot
                # supplies the copy until the epoch boundary.
                after = max(trace[cut + 1 : last], default=0)
                recycled = max(high, after + 1, trace[last] + 2)
                rows.append(
                    [x, reads, cut, with_copy, with_latch, recycled, data["peak"]]
                )
    counts = Counter(
        (a <= peak, b <= peak, c <= peak) for _, _, _, a, b, c, peak in rows
    )
    return [sorted(counts.items()), rows[:1]]


def run(times, inputs):
    return eml.run(times, inputs, fixed)

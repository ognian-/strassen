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
                # Displace at cut. Keep the second latch until the last read,
                # or have the first read place a copy in an ordinary slot.
                base = max(data["trace"][reads[0] : reads[-1] + 1])
                rows.append([x, reads, cut, reads[-1] - cut, base + 1])
    counts = Counter(
        (len(R), fee, peak <= data["peak"]) for x, R, cut, fee, peak in rows
    )
    return [
        sorted(counts.items()),
        min(rows, key=lambda t: (t[-2], t[-1]), default=None),
        max(rows, key=lambda t: t[-2], default=None),
    ]


def run(times, inputs):
    return eml.run(times, inputs, fixed)

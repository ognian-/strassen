from ..thirtythree import eml
from itertools import combinations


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
        epochs.append((old, demands))
    valid = set.intersection(
        *[{j for j, x in enumerate(old) if x is not None} for old, d in epochs]
    )
    choices = []
    for k in (1, 4, 8, 12, 15):
        if len(valid) < k:
            # For 15 entries certify whether each side of a single
            # switch admits a bank. Each bank must consist of live IDs.
            sets = [{j for j, x in enumerate(z) if x is not None} for z, t in epochs]
            cuts = [
                [len(set.intersection(*sets[:i])), len(set.intersection(*sets[i:]))]
                for i in range(1, len(sets))
            ]
            assert not any(min(row) >= k for row in cuts)
            choices.append([k, None, None, cuts])
            continue
        a = [(10**9, 0)] * len(epochs)
        b = a[:]
        for J in combinations(sorted(valid), k):
            m = sum(1 << j for j in J)
            vals = [
                max(data["peak"], max(v + (m & t).bit_count() for t, v in d.items()))
                for old, d in epochs
            ]
            u = v = 0
            for i, z in enumerate(vals):
                u = max(u, z)
                v = max(v, vals[-1 - i])
                a[i] = min(a[i], (u, m))
                b[-1 - i] = min(b[-1 - i], (v, m))
        choices.append(
            [
                k,
                a[-1],
                min(
                    (
                        [max(x[0], y[0]), i, x, y]
                        for i, (x, y) in enumerate(zip(a, b[1:]))
                    ),
                    default=None,
                ),
            ]
        )
    return [len(epochs), sorted(valid), data["gates"], choices]


def run(times, inputs):
    from .common import get

    data = eml.run(times, inputs, fixed)
    for (edits, rows), (e, control) in zip(data, get("eml"), strict=True):
        for (life, size, r), (old_life, old_size, curve, _) in zip(
            rows, control, strict=True
        ):
            assert (life, size) == (old_life, old_size)
            for value, (k, bank, change, *_) in zip(curve, r[-1], strict=True):
                if bank:
                    assert bank[0] == value == change[0]
    return data

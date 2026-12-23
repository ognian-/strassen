"""Replay a local transposition of the actual producer and reprice the arena."""

from ..thirtyfive.returns import b, solve
from ..twentyseven.boxes import wires
from ..fortytwo.common import get


def run(times, inputs, moves=None):
    name, r, f, k, order, n, returns, *_ = b.get("boxes")["rows"][41]
    raw = b.circuits()[name]
    base = b.schedule(raw, r, f, k)[0]
    peak = get("returns")["peak"]
    rows = []
    from itertools import permutations

    swaps = [
        (i, j)
        for i in range(43, len(order))
        for j in range(i + 1, min(len(order), i + 4))
    ]
    seen = set()
    for (i, j), (a1, b1) in moves(order) if moves else permutations(swaps, 2):
        if moves is None and max(i, a1) > min(j, b1):
            continue
        h = order[:]
        h[i], h[j] = h[j], h[i]
        h[a1], h[b1] = h[b1], h[a1]
        if tuple(h) in seen:
            continue
        seen.add(tuple(h))
        positions = [order.index(v) for v in h]
        gap = sum(x > y for k, x in enumerate(positions) for y in positions[k + 1 :])
        ids = {v: v for v in range(17)}

        def read(x):
            return ids[abs(x)] * (1 if x >= 0 else -1)

        ops = []
        for q in h:
            a, z, d = raw["ops"][q - 17]
            if abs(a) not in ids or not d and abs(z) not in ids:
                break
            ops.append([read(a), z if d else read(z), d])
            ids[q] = len(ops) + 16
        else:
            outs = list(map(read, raw["outputs"]))
            seq = wires(dict(ops=ops, outputs=outs))
            assert seq == [base[order.index(j)] for j in h]
            new = []
            for x in outs:
                new.append([max(abs(x) - 16, new[-1][0] if new else 0), x])
            if not gap:
                assert new == returns
            pool = {t: w for t, w, *_ in b.shared(seq, new)["trace"]}
            z = solve(new, pool, peak)
            if z:
                rows.append([z[0] + gap, z[0], [i, j, a1, b1], gap, new, z[1]])

    return dict(
        control=len(seen),
        best=min(rows),
        raw=min(rows, key=lambda t: t[1]),
        trials=[r[:4] for r in rows],
    )

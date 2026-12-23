"""All permutations moving each suffix producer by at most one place."""

from functools import cache
from itertools import groupby

from ..fortythree.returns import b, get, solve
from ..twentyseven.boxes import wires


def run(times, inputs):
    name, r, f, k, order, n, returns, *_ = b.get("boxes")["rows"][41]
    raw = b.circuits()[name]
    base = b.schedule(raw, r, f, k)[0]
    peak = get("returns")["peak"]
    assert all(all(x) for x in base[41:])
    assert len(order) == 74 and all(
        order[i] not in [abs(a), abs(t) if not d else -1]
        for i in range(43, 73)
        for a, t, d in [raw["ops"][order[i + 1] - 17]]
    )
    pool = {t: w for t, w, *_ in b.shared(base, returns)["trace"]}
    assert all(peak - w == 2 for t, w in pool.items() if t >= 50)
    # Disjoint adjacent swaps. Carry only the swaps touching a return.
    active = {abs(x) - 17 for t, x in returns}

    @cache
    def variants(i):
        if i >= 73:
            return {(): (1, ())}
        options = variants(i + 1).copy()
        for signature, (count, swaps) in variants(i + 2).items():
            key = (i, *signature) if {i, i + 1} & active else signature
            size, best = options.get(key, (0, (i, *swaps)))
            options[key] = size + count, min(best, (i, *swaps), key=len)
        return options

    classes = {}
    for count, swaps in variants(43).values():

        def moved(x):
            j = abs(x) - 17
            return (abs(x) + (j in swaps) - (j - 1 in swaps)) * (1 if x > 0 else -1)

        new = []
        for _, v in returns:
            x = moved(v)
            new.append([max(abs(x) - 16, new[-1][0] if new else 0), x])
        # Every load between successive reads is monotone. All reads
        # from output 2 onward have the same residual capacity. No
        # lifetimes have expired at either of the first two reads.
        dates = sorted({t for t, x in new})
        assert new[2][0] >= 64 and new[1][0] <= 51
        assert all(abs(x) - 8 >= new[1][0] for _, x in new)
        key = tuple(
            tuple(sorted(sum(t > abs(x) - 8 for t in dates) for _, x in group))
            for _, group in groupby(new, lambda z: z[0])
        )
        size, best = classes.get(key, (0, (len(swaps), swaps, new)))
        classes[key] = size + count, min(best, (len(swaps), swaps, new))
    rows = []
    for count, (fee, swaps, new) in classes.values():
        arrangement = list(order)
        for i in swaps:
            arrangement[i], arrangement[i + 1] = arrangement[i + 1], arrangement[i]
        ids = {x: x for x in range(17)}

        def read(x):
            return ids[abs(x)] * (1 if x >= 0 else -1)

        ops = []
        for x in arrangement:
            a, t, d = raw["ops"][x - 17]
            ops.append([read(a), t if d else read(t), d])
            ids[x] = len(ops) + 16
        outs = list(map(read, raw["outputs"]))
        seq = wires(dict(ops=ops, outputs=outs))
        assert outs == [x for _, x in new] and seq == [
            base[order.index(j)] for j in arrangement
        ]
        assert pool == {t: w for t, w, *_ in b.shared(seq, new)["trace"]}
        bill, path, _ = solve(new, pool, peak)
        rows.append([bill + fee, bill, swaps, count, new, path])
    return dict(
        total=sum(q[3] for q in rows),
        signatures=len(variants(43)),
        classes=len(rows),
        best=min(rows),
        raw=min(q[1] for q in rows),
        prices=[q[:4] for q in rows],
    )

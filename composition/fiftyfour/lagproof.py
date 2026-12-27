"""Sharp continuation bounds, delayed commitment and byte rewrites."""

from ..liv_pilot.bytebook import pack
from ..liv_pilot.frames import START, VALUES, G, L, change, decode, header
from ..liv_pilot.frames import paths as pilot_paths
from ._lagproof import (
    ENDS,
    PERIOD,
    after,
    before,
    block,
    cheapest,
    emit,
    head,
    minima,
    route,
    states,
)


def offsets(mode):
    # Both orientations, including the possibly more expensive shorter suffix.
    s, t = ((8, 7), (7, 8)) if mode == L else ((2, 1), (8, 9))
    pair = (19, 23) if mode == L else (23, 19)
    triple = (3, 5, 7) if mode == L else (2, 2, 2)
    if mode == L:
        lead = 13
        starts = ((6, 5), (7, 6), (7, 6))
        tails = ((2, 3),) * 3
        last = ((11, 7),) * 3
    else:
        lead = 5
        starts = ((8, 1), (2, 3), (2, 3))
        tails = ((3, 4), (1, 6), (1, 6))
        last = ((2, 7), (3, 23), (3, 23))

    def example(d, data, first, second, cost):
        full = cheapest(mode, data, first)
        short = cheapest(mode, data[d:], second)
        assert short["bits"] - full["bits"] == cost
        return {
            "drop": d,
            "data": data,
            "full": full,
            "short": short,
            "difference": cost,
        }

    rows = [example(0, pair, s, t, -6), example(0, pair, t, s, 6)]
    for i, (low, high) in enumerate(((-16, 16), (-25, 12), (-35, 11))):
        d = i + 1
        data = (255,) * d + (pair if d < 3 else triple)
        x, y = (
            (s, t) if d < 3 else (((4, 5), (1, 2)) if mode == L else ((2, 3), (6, 1)))
        )
        rows.append(example(d, data, x, y, low))
        data = (0, lead)[2 - i :] + (0, 0, 0) + last[i]
        rows.append(example(d, data, starts[i], tails[i], high))
    return rows


def mergers(mode):
    # First tie survives every single-record observation. Also test paths
    # five or six bits behind, with a different number of blocks than the leader.
    data, five, six = (
        ((0, 17, 24, 9), ((0, 12, 25, 17), (13, 17)), ((0, 16, 24, 21), (5, 7)))
        if mode == L
        else ((0, 8, 20, 25), ((0, 25, 4, 7), (19, 17)), ((0, 10, 21, 7), (2, 13)))
    )
    cost, tied = minima(mode, data)
    assert len(tied) == 2 and len(tied[0]) != len(tied[1])
    winners = []
    for path in tied:
        _, state = emit(mode, True, data, path)
        q = state[1]
        suffix = (VALUES[q - 1], VALUES[change(mode, state, q)[1] - 1])
        assert minima(mode, data + suffix[:1])[0] == cost + 4
        value, plans = minima(mode, data + suffix)
        assert value == cost + 8 and len(plans) == 1 and plans[0][:-2] == path
        winners.append({"path": path, "state": state, "suffix": suffix})
    assert winners[0]["state"][1] == winners[1]["state"][1]
    result = {"tied": data, "cost": cost, "winners": winners, "gaps": []}
    for gap, (x, y) in ((5, five), (6, six)):
        early, best = minima(mode, x)
        final, winners = minima(mode, x + y)
        assert len(best) == 1 and final == early + gap + 8 and len(winners) == gap - 4
        assert any(
            len(w[:-2]) != len(best[0])
            and len(emit(mode, True, x, w[:-2])[0]) == early + gap
            for w in winners
        )
        if gap == 6:
            assert any(w[:-2] == best[0] for w in winners)
        result["gaps"].append(
            {
                "prefix": x,
                "suffix": y,
                "first": best[0],
                "price": early,
                "whole": winners,
                "minimum": final,
            }
        )
    return result


def certify(mode, mixed):
    order = states(mode)
    prefix = before(mode, mixed)
    step = 35 if mixed else 36
    costs = []
    cuts = []
    rows = []
    for bit in (0, 1):
        suffix = after(mode, mixed, bit, 4)
        later = after(mode, mixed, bit, 8)
        assert all(
            {s: v + step for s, v in x.items()} == y
            for x, y in zip(suffix, later, strict=True)
        )
        prices = {
            (i, s): v + suffix[i][s]
            for i, front in enumerate(prefix)
            for s, v in front.items()
        }
        opt = min(prices.values())
        costs.append(opt)
        cuts.append(sorted(key for key, value in prices.items() if value == opt))
        for guess in {bit, 0}:
            path = route(mode, mixed, 4, bit, guess)
            code, state = emit(mode, mixed, block(mode, 4, bit), path)
            assert state == START and len(code) == opt + (guess != bit)
            if not mixed:
                blob = header(mode, 13) + pack(code)
                assert decode(blob) == bytes(block(mode, 4, bit))
        rows.append(
            {
                "ending": ENDS[mode][bit],
                "optimum": opt,
                "cuts": cuts[-1],
                "returning": route(mode, mixed, 4, bit),
                "suffix": [[x[s] for s in order] for x in suffix],
            }
        )
    assert costs[0] == costs[1] + 1 and not set(cuts[0]).intersection(cuts[1])
    return {
        "states": order,
        "head": head(mode),
        "prefix": [[x.get(s) for s in order] for x in prefix],
        "branches": rows,
        "increase_per_four": step,
    }


def cycle(mode):
    rival = G if mode == L else L
    q = START
    for x in PERIOD[mode]:
        assert VALUES[q[1] - 1] == x
        q = change(mode, q, q[1])
    assert q == START
    # Rival cannot supply a full three-byte run of exact predictions.
    live = states(rival)
    for x in PERIOD[mode][:3]:
        live = {change(rival, s, s[1]) for s in live if VALUES[s[1] - 1] == x}
    assert not live
    return PERIOD[mode]


def sizes(mode, mixed, proof, d, m):
    # Choose the separator length to allow byte calibration in mixed mode.
    ell = max(1, (d + 3) // 4)
    if mixed:
        ell += (int(mode == G) - ell) % 4
    k = 4 * ell
    c = proof["branches"][0]["optimum"] + proof["increase_per_four"] * (ell - 1)
    p = 3 + int(mixed)
    t = len(PERIOD[mode])
    length = t * (m * (c + 1) + 3 * p + 1)
    length = next(i for i in range(length, length + 8) if (m * c + p * i) % 8 == 0)
    base = m * c + p * length
    n = m * (k + 9) + length
    assert min(8 * n, p * (length - 3) + length // t - 1) >= base + m
    size = len(header(mode, n))
    assert len(header(0, n)) == size
    return {
        "delay": d,
        "blocks": m,
        "separator": k,
        "tail": length,
        "source": n,
        "header_bytes": size,
        "constant_strategy_bits": base,
        "minimax_bits": m,
        "minimax_bytes": m // 8,
    }


def pilot_patch(k):
    # First provisional record encodes 2 relative to predicted label 2.
    assert k % 4 == 3
    first = (2,) + (23,) * k
    stream, _ = emit(G, False, first, [(1, 2)] + [(1, 9)] * k)
    pending = len(stream) % 8
    assert pending == 7 and stream[-7:] == "1" * 7
    committed = pack(stream[:-pending])
    assert committed == b"\x97" + b"\xff" * (len(committed) - 1)
    for tail, labels, trigger in (
        ((2, 7, 7), (2, 4, 4), 2),
        ((17, 2, 7), (8, 1, 4), 1),
    ):
        data = first + tail
        path = [(1, j) for j in (trigger,) + (9,) * k + labels]
        target, _ = emit(G, False, data, path)
        prefix = (b"\xc7" if trigger == 1 else b"\x97") + committed[1:]
        if trigger == 1:
            prefix += b"\xff"
        assert pack(target).startswith(prefix)
        assert decode(header(G, len(data)) + pack(target)) == bytes(data)
    return {
        "repeats": k,
        "emitted_bytes": len(committed),
        "pending": pending,
        "writes": 1,
    }


def rewrite(mode, d, h):
    """Fixed width. Switch phase once, then replace differing committed bytes."""
    assert d >= 3 and h >= 4
    k = d + h
    left = head(mode) + (255,) * h
    paths = [route(mode, False, k, bit) for bit in (0, 1)]
    starts = [emit(mode, False, head(mode), path[:5])[0] for path in paths]
    a, b = sorted(range(2), key=lambda x: len(starts[x]))
    delta = len(starts[b]) - len(starts[a])
    assert delta == (2 if mode == L else 1)
    part = paths[a][: 5 + h]
    first = h // 2
    for i in range(delta):
        pos = 5 + first + i
        q = emit(mode, False, left[:pos], part[:pos])[1][1]
        part[pos] = (1, q)
    provisional, _ = emit(mode, False, left, part)
    assert len(provisional) == len(starts[a]) + 9 * h + 10 * delta
    committed = len(provisional) // 8
    early = bytearray(pack(provisional[: 8 * committed]))
    charged = []
    outputs = []
    for bit, path in enumerate(paths):
        data = block(mode, k, bit)
        stream, _ = emit(mode, False, data, path)
        exact = pack(stream)
        outputs.append(exact)
        assert 8 * committed <= len(starts[bit]) + 9 * k
        revised = early.copy()
        changed = 0
        for i in range(committed):
            if revised[i] != exact[i]:
                changed += 1
                revised[i] = exact[i]
        charged.append(changed)
        assert decode(header(mode, len(data)) + revised + exact[committed:]) == bytes(
            data
        )
    start = (len(starts[b]) + 7) // 8
    stop = (len(starts[a]) + 9 * h) // 8
    assert all(outputs[0][i] != outputs[1][i] for i in range(start, stop))
    # Each 255 costs at least nine. Replacing a longer record by a
    # literal saves more than the maximum change in continuation cost.
    assert pilot_paths(mode, head(mode))[0] == len(starts[a])
    for bit, path in enumerate(paths):
        _, optimum = pilot_paths(mode, head(mode) + ENDS[mode][bit])
        assert {w[:5] for w in optimum} == {tuple(j for _, j in path[:5])}
    guaranteed = stop - start
    return {
        "delay": d,
        "disclosed_after": h,
        "emitted_bytes": committed,
        "writes": charged,
        "unavoidable": (guaranteed + 1) // 2,
    }


def passage_cut():
    """Direct word spans in the arbitrary-length interval relaxation."""

    # Every (1,0) needs an exception at (u,v)=(1,12).
    def quote(h, width=13):
        extra = h if width == 13 else 0
        words = (h * width + 22 * extra + 63) // 64

        def spans(base, size, count):
            return sum(
                1 + ((base + (i + 1) * size - 1) // 64 - (base + i * size) // 64)
                for i in range(count)
            )

        # One descriptor access per requested pair.
        reads = h + spans(0, width, h) + spans(width * h, 22, extra)
        return 4 + 8 * words + reads

    original = quote(4096)
    split = quote(2047) + quote(2049)
    repaired = quote(2046) + 2 * quote(1, 24) + quote(2048)
    assert split - original > 40 and repaired - original <= 40
    return {"base": original, "odd": split, "two_singletons": repaired}


def run(times, inputs):
    results = {}
    for mode, name in ((L, "line"), (G, "square")):
        row = {
            "offsets": offsets(mode),
            "period": cycle(mode),
            "mergers": mergers(mode),
        }
        for mixed in (False, True):
            proof = certify(mode, mixed)
            proof["sizes"] = [
                sizes(mode, mixed, proof, d, m)
                for d in (3, 4, 17, 100)
                for m in (1, 8, 35)
            ]
            row["mixed" if mixed else "single"] = proof
        row["overwrites"] = [
            rewrite(mode, d, h) for d in (3, 17) for h in (4, 30, 300, 3000)
        ]
        results[name] = row
    results["pilot"] = [pilot_patch(4 * t + 3) for t in (0, 1, 10, 100)]
    results["passage_cut"] = passage_cut()
    return results

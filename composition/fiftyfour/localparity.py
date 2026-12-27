"""Every fixed local parity optimum and an adaptive reader on each address fibre."""

from collections import Counter

from ._paritytuples import installs, output
from ._tuplereads import census, policy_map, unpack, width


def run(times, inputs):
    _, frames, keys = census()
    shared = list(installs(frames))
    prices, menus, summary = output(keys, shared)
    digit, _ = policy_map(keys)
    winners = {}
    counts = Counter()
    summary["local_kernel_ties"] = sum(a["ties"] for a in prices.values())
    for (m, F), a in prices.items():
        b = digit[m, F]
        n = width(len(F))
        cost = b[0][0].bit_count()
        k = a["fixed"]
        d = a["depth"]
        assert k <= cost and d <= b[2]
        counts[m, k - n, d - n] += 1
        for label, gain in (
            ("fixed_digit_minus_parity", cost - k),
            ("adaptive_digit_minus_parity", b[2] - d),
            ("parity_fixed_minus_adaptive", k - d),
            ("extra", d - n),
        ):
            order = (-gain, m, len(F), F)
            if label not in winners or order < winners[label][0]:
                winners[label] = (
                    order,
                    {
                        "gain": gain,
                        "names": [unpack(x, m) for x in F],
                        "remaining": m,
                        **a,
                        "digit": [cost, b[2]],
                    },
                )
    controls = []
    for g, L in sorted(frames.items()):
        m = g[-1]
        q = width(31 * m)
        peak = [0] * 3
        total = [0] * 5
        for t, F in L:
            if len(F) == 1:
                continue
            a = prices[m, F]
            f, d, s = a["fixed"], a["depth"], a["sum"]
            h = width(len(F))
            peak = [max(x, y) for x, y in zip(peak, (h, f, d))]
            for i, v in enumerate(
                (len(F) * h, len(F) * f, s, (q + 1) * s, (len(F) - 1) * q)
            ):
                total[i] += v
        controls.append([*g, peak, total])
    examples = []
    for b, o, m in [("mirror", 3, 3), ("mirror", 3, 2), ("square", 3, 3)]:
        L = frames[b, o, 0, m]
        if b == "mirror":
            t, F = next(
                (t, F)
                for t, F in L
                if t == ((3, (), (1, 1, 3)) if m == 3 else (3, (2,), (4, 5)))
            )
        else:
            t, F = max(L, key=lambda row: len(row[1]))
        examples.append([b, o, t, len(F), prices[m, F]])
    return {
        "summary": summary,
        "excess": sorted(counts.items()),
        "examples": examples,
        "gains": {k: x for k, (_, x) in winners.items()},
        "installs": [[*g, n, a] for (g, D, n), a in zip(shared, menus, strict=True)],
        "columns": "board observation case remaining peaks(rank fixed depth) totals(rank fixed adaptive private tree_address)",
        "controls": controls,
    }

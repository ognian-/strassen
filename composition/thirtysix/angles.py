from ..thirtythree.angles import measure
from collections import defaultdict


def one(offset):
    result = []
    for delta in [-2, 0, 2]:
        both = []
        for root in [False, True]:
            groups = defaultdict(lambda: [0] * 4)
            x = measure(root, stratify=True, shift=delta, offset=offset)
            for (p, g, shift, s, h), count in x["exposure"]:
                groups[p, g, shift][2 * s + h] += count
            both.append(groups)
        rows = []
        for k in sorted(both[0].keys() & both[1].keys()):
            if all(sum(t[k][:2]) * sum(t[k][2:]) for t in both):
                rows.append([k, *[t[k] for t in both]])
        result.append(dict(common=rows, all=[sorted(t.items()) for t in both]))
    return result


def run(times, inputs):
    result = []
    for offset in (0, 2, 4):
        rows = one(offset)
        groups = [
            {(p, tuple(pair)): v for (p, pair, shift), *v in r["common"]} for r in rows
        ]
        result.append(
            [
                offset,
                rows,
                [
                    [k, [g[k] for g in groups]]
                    for k in sorted(set.intersection(*map(set, groups)))
                ],
            ]
        )
    return result

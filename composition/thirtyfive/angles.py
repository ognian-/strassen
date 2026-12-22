from ..thirtythree.angles import measure
from collections import defaultdict


def run(times, inputs):
    result = []
    for delta in [-2, 2]:
        both = []
        for root in [False, True]:
            groups = defaultdict(lambda: [0] * 4)
            x = measure(root, stratify=True, shift=delta)
            for (p, g, shift, s, h), count in x["exposure"]:
                groups[p, g, shift][2 * s + h] += count
            both.append(groups)
        rows = []
        for k in sorted(both[0].keys() & both[1].keys()):
            if all(sum(t[k][:2]) * sum(t[k][2:]) for t in both):
                rows.append([k, *[t[k] for t in both]])
        result.append(dict(common=rows, all=[sorted(t.items()) for t in both]))
    return result

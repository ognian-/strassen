"""Which live-bit changes must be disclosed, including the reappearance of a price."""

from collections import Counter

from ..fortyseven.common import get
from ._armbook import Repairs, indices


def run(times, inputs):
    panel = get("armchoices", inputs)
    p = Repairs()
    lengths = list(map(len, panel["masks"]))
    costs = [min((lengths[j] for j in X), default=None) for X in panel["families"]]
    ladders = [[costs[j] for j in r] for r in panel["ladders"]]
    all_sets = {}
    records = []
    histories = []
    for i, (I, R) in enumerate(panel["sources"]):
        _, w, _, live = p.source(I)
        archive = []
        data = []
        for f in [0, 1]:
            row = []
            curve = []
            for b, d in enumerate(ladders[R[0][1 + f]]):
                if d is None:
                    row.append(None)
                    curve.append(None)
                    continue
                shifts = Counter()
                for r in R[1:]:
                    v = ladders[r[1 + f]][b] - d
                    shifts[v] |= 1 << r[0]
                assert shifts[-1] | shifts[0] | shifts[1] == live
                row.append(
                    [
                        d,
                        all_sets.setdefault(shifts[1], len(all_sets)),
                        all_sets.setdefault(shifts[-1], len(all_sets)),
                    ]
                )
                curve.append((shifts[1], shifts[-1]))
            archive.append(row)
            data.append(curve)
        histories.append([int(w == 199), data])
        records.append(archive)
    cover = []
    for start, ids in [
        ("historical", range(16)),
        ("empty", [i for i in range(22) if not histories[i][0] or i >= 16]),
        ("both", range(22)),
    ]:
        for adj in [0, 1]:
            E = []
            for j in range(28 - adj):
                L = []
                for f in [0, 1]:
                    plus = 0
                    minus = 0
                    used = 0
                    for i in ids:
                        delta, data = histories[i]
                        R = data[f][j + delta * adj]
                        if R is not None:
                            plus |= R[0]
                            minus |= R[1]
                            used += 1
                    L.append(
                        [
                            used,
                            all_sets.setdefault(plus, len(all_sets)),
                            all_sets.setdefault(minus, len(all_sets)),
                        ]
                    )
                E.append(L)
            cover.append([start, adj, E])
    return {
        "sets": [list(indices(V)) for V in all_sets],
        "sources": records,
        "common": cover,
    }

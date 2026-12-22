"""Expose matched labelled clades and the physical flip masks."""

from ..thirtythree.angles import measure
from .common import get
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor


def one(job):
    root, o, s = job
    counts = defaultdict(lambda: [0, 0])
    labels = {}

    def see(pos, i, g, p, q, hit):
        key = (pos, i, g)
        counts[key][0] += 1
        counts[key][1] += hit
        labels[key] = (p, q)

    measure(root, stratify=True, offset=o, shift=s, observer=see)
    old = get("angles")[o // 2][1][1 + s // 2]["all"][int(root)]
    assert sum(a[0] for a in counts.values()) == sum(sum(a) for k, a in old)
    assert sum(a[1] for a in counts.values()) == sum(a[1] + a[3] for k, a in old)
    return {k: [*labels[k], *v] for k, v in counts.items()}


def run(times, inputs):
    result = []
    with ProcessPoolExecutor(3) as pool:
        for root in (False, True):
            panels = list(
                pool.map(one, [(root, o, s) for o in (0, 2, 4) for s in (-2, 0, 2)])
            )
            keys = set.intersection(*map(set, panels))
            rows = []
            for k in sorted(keys):
                Q = [p[k] for p in panels]
                assert Q[1] == Q[4] == Q[7]
                assert all(
                    (p ^ Q[1][0]).bit_count() == (0 if i % 3 == 1 else 2)
                    and q == Q[1][1]
                    for i, (p, q, n, a) in enumerate(Q)
                )
                rows.append(
                    [
                        k,
                        Q,
                        [
                            sum(
                                a * m != b * n
                                for p, q, n, a in Q[i::3]
                                for _, _, m, b in Q[i::3]
                            )
                            // 2
                            for i in [0, 2]
                        ],
                    ]
                )
            result.append(dict(populations=list(map(len, panels)), matched=rows))
    return result

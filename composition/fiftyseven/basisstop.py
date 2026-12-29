"""Change one intermediate checkpoint, keeping the six terminal readings."""

from collections import Counter

import numpy as np

from ..fiftyfour import _addresses as ad
from ._stops import canonical, legal, minor, modify, order_cases, replacements


def run(times, inputs):
    code, O, W, _plan, offer = order_cases()
    R, A = ad.inverse(7, W)
    old = set(map(canonical, W))
    all_choices = Counter()
    changed = {}
    complete = Counter()
    singular = Counter()
    menu = Counter()
    useful = []
    hard = []
    dat = {}
    for i, dist, moves, l, r, gone, added, unique in replacements(code, O, W):
        shortest = dist == moves
        all_choices[moves, shortest] += 1
        if not unique or any(canonical(x) in old for x in added):
            continue
        complete[len(gone), shortest] += 1
        if not gone:
            continue
        tags = tuple(sorted(gone)), tuple(sorted(map(canonical, added)))
        if tags in changed:
            continue
        changed[tags] = True
        det, M = minor(R, gone, added)
        if abs(det) != 1:
            singular[len(gone), shortest, abs(det) > 0] += 1
            continue
        H = modify(R, R[offer], gone, added, M)
        gcds = np.gcd.reduce(abs(H), axis=0)
        charged = int((abs(H) != 1).all(axis=0).sum())
        largest = int(abs(H).max())
        robust = bool(np.all(gcds == 1))
        menu[robust, len(gone), shortest] += 1
        if not robust:
            continue
        key = [i, l, r, gone, added, dist, moves]
        useful.append([charged, largest, *key])
        if 267 in gone or not np.array_equal(H[:, 267], R[offer, 267]):
            hard.append([charged, largest, *key])
        if charged <= 41 or len(dat) < 1:
            data = [
                int(abs(modify(R, A, gone, added, M)).max()),
                int(np.count_nonzero(H)),
            ]
            dat[len(useful) - 1] = data
    return {
        "types": [len(d) for d in legal()],
        "alternatives": [[*k, v] for k, v in sorted(all_choices.items())],
        "distinct": [[*k, v] for k, v in sorted(complete.items())],
        "new_designs": len(changed),
        "rejected": [[*k, v] for k, v in sorted(singular.items())],
        "bases": [[*k, v] for k, v in sorted(menu.items())],
        "survive": len(useful),
        "summary": [[k, v] for k, v in sorted(Counter(s[0] for s in useful).items())],
        "touches_hard": len(hard),
        "all": sorted(useful)[:24],
        "hard": sorted(hard)[:12],
        "preserved": [[useful[k], v] for k, v in dat.items()],
    }

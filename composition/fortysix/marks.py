"""Branch-specific optional renewal at every eligible first reset."""

from itertools import product

from ..fortyfive.marks import run as replay


def search(audit, L, N):
    places = []
    for p, (warm, cert, _, _, _, reset) in N.items():
        if not reset or not (warm & ~cert):
            continue
        if not any(tuple(t[: len(p)]) == p for t, _ in L):
            continue
        if not any(N[p[:j]][-1] for j in range(len(p)) if p[:j] in N):
            places.append((p, warm & ~cert))
    rows = []
    for choice in product(*[[v for v in range(4) if not v & ~m] for p, m in places]):
        menu = dict(zip([p for p, m in places], choice))
        peak, log, _ = audit(menu)
        cost = sum(x.bit_count() for x in choice) + sum(x.bit_count() for p, x in log)
        rows.append([peak, cost, choice])
    return dict(
        places=places, rows=rows, best=min((c, k) for p, c, k in rows if p <= 18)
    )


def run(times, inputs):
    return replay(times, inputs, search)

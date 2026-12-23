"""Match representatives modulo the sum of the two allowed kernels."""

from ..fortyfive.transport import run as rebuild


def run(times, inputs, labels=False):
    from itertools import product

    from ..geometry import basis
    from .common import old

    rows = []

    def record(G, possible, req, span):
        rows.append((req, span))

    rebuild(times, inputs, record, originals=True, include_basis=True)
    opts = old("transport")["failures"]
    (A, H), (B, K) = rows[1:3]
    R = sorted(basis(H + K))

    def reduce(x):
        for v in reversed(R):
            x = min(x, x ^ v)
        return x

    log = []
    from collections import defaultdict

    for c, d in product(opts[1][1][3], opts[2][1][3]):
        X, Y = defaultdict(list), defaultdict(list)
        for idx in c:
            X[reduce(A[idx])].append(A[idx])
        for idx in d:
            Y[reduce(B[idx])].append(B[idx])
        pairs = [(x, y) for k in X for x, y in zip(X[k], Y[k])]
        log.append([len(c), len(d), len(pairs), pairs])
        if labels:
            log[-1].extend([[A[idx] for idx in c], [B[idx] for idx in d]])
    return {"bases": [H, K], "rows": log}

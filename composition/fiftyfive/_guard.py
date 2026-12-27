"""One certified pair. No addresses or cardinalities are disclosed during an interruption."""

import itertools
from functools import lru_cache

from ..fiftyfour._steer import N

M = 8
NB = N // M
BLOCKS = tuple(range(NB))


def best(values):
    return tuple(sorted(values, reverse=True)[:2])


def winners(V):
    return best((v, -i) for i, v in enumerate(V))


@lru_cache(maxsize=16384)
def certificate(X, b, left=None, right=None):
    # Both neighbouring values have already been visited except at
    # a boundary, where we use only the paid side. Cut zero is immutable.
    m = len(X)
    assert m == M and all(abs(x - y) <= 1 for x, y in itertools.pairwise(X))
    start = m * b
    u, v, z, *_ = sorted(((x, -(i + start)) for i, x in enumerate(X)), reverse=True)
    fixed = True
    for i, x in enumerate(X):
        j = -(i + start)
        adj = X[max(0, i - 1) : i] + X[i + 1 : i + 2]
        if i == 0 and left is not None:
            adj += bytes([left])
        if i == m - 1 and right is not None:
            adj += bytes([right])
        lo, hi = (max(adj) - 1, min(adj) + 1) if j else (x, x)
        if j in (u[1], v[1]):
            if (lo, j) <= z:
                return None
            fixed &= lo == hi
        elif (hi, j) >= v:
            return None
    # Orientation encodes reread-both or use-as-is. Block address
    # follows from the positions. The escrow identifies local vs global.
    return (u, v) if fixed else (v, u)


def local(V, blocks):
    deferred = None
    for b in blocks:
        P = certificate(
            V[b * M : (b + 1) * M],
            b,
            V[b * M - 1] if b - 1 in blocks else None,
            V[(b + 1) * M] if b + 1 in blocks else None,
        )
        if P:
            if P[0] > P[1]:
                return P
            if deferred is None:
                deferred = P
    return deferred


def retain(balance, p, mode, summary, candidate):
    if mode == "guard" and candidate and balance >= p + 2:
        return p, (2, candidate)
    if mode in ("guard", "global") and balance >= p + 1:
        return p, (1, tuple(summary))
    return 0, None


def resolve(token, V):
    # Only called with a valid token or by the untrusted reuse control.
    limit, P = token
    if limit == 1:
        return P, (), N - 1
    b = -P[0][1] // M
    R = P
    moved = P[0] < P[1]
    if moved:
        R = best((V[-j], j) for _, j in P)
    scan = [a for a in BLOCKS if a != b]
    other = [(V[i], -i) for a in scan for i in range(a * M, (a + 1) * M)]
    return best([*R, *other]), scan, M - 1 - 2 * int(moved)


def service(balance, token, q, events, V):
    # balance already reflects the paid copy. Decide to request a
    # validity bit before seeing the number of debits on the counter.
    limit = 0 if token is None else token[0]
    ask = bool(token and balance - limit >= q)
    tracked = min(limit, events)
    receipt = q * int(ask)
    assert tracked + receipt <= balance
    valid = ask and tracked < limit
    if valid:
        summary, scanned, refund = resolve(token, V)
    else:
        summary, scanned, refund = winners(V), BLOCKS, 0
    assert summary == winners(V)
    # Independent ledger of reads. Reread winners cost two and fetch
    # of a valid stored pair costs one, included in the net refund.
    assert N - refund == M * len(scanned) + int(valid) * (
        1 + 2 * int(limit == 2 and token[1][0] < token[1][1])
    )
    return tracked, receipt, refund, summary, scanned


def rates(k, changing):
    # The retrieval price is for the preceding issue.
    return ((1, 3, 6, 2)[k % 4], (3, 1, 2, 4)[(k - 1) % 4]) if changing else (1, 1)

"""Disjoint settings versus parity on all 184 available columns."""

from itertools import combinations

from ..fortyseven.common import past
from ._write import emit


def run():
    _, (num, d, t, V), _ = next(a for a in past(64, "pivotodd") if a[0] == 26)
    pairs = []
    for i, j in combinations(range(len(V)), 2):
        pairs.extend((i, j, k) for k in range(j + 1, len(V)) if V[i] ^ V[j] ^ V[k] == t)
    print(num, d, len(pairs), len(set.union(*map(set, pairs))), flush=True)
    mask = [sum(1 << j for j in v) for v in pairs]

    def search(x, M, n):
        if len(x) == n:
            return x
        for i, k in enumerate(M):
            q = search(
                x + [pairs[mask.index(k)]], [z for z in M[i + 1 :] if not z & k], n
            )
            if q:
                return q

    v = search([], mask, 4)
    print(v, flush=True)
    return {"triples": pairs, "packing": v}


if __name__ == "__main__":
    emit(run)

"""Sufficient panels from two-point determinant identities."""

from itertools import combinations

from ..fortyseven.common import past


def run():
    U = range(6)
    E = list(combinations(U, 2))
    boards = list(map(set, combinations(U, 4)))
    contain = [sum(1 << j for j, U in enumerate(boards) if set(e) <= U) for e in E]
    change = [
        sum(1 << j for j, U in enumerate(boards) if len(set(s) & U) == 1)
        for k in (1, 2)
        for s in combinations(range(6), k)
    ]
    keep = []
    for n in range(1, 6):
        cert = []
        for S in combinations(range(15), n):
            lost = 0
            for i in S:
                lost |= contain[i]
            p = min((v & ~lost).bit_count() for v in change)
            if p < 3:
                continue
            q = min(
                sum(sum(set(E[j]) <= U for j in T) == 1 for U in boards)
                for k in range(1, n + 1)
                for T in combinations(S, k)
            )
            if q >= 3:
                cert.append([[E[i] for i in S], p, q])
        keep.append(cert)
        if not cert:
            break
    old = past(57, "observations")["rdic"]
    assert [len(t) for t in old["forest"]["swap"]] == [2, 0, 8]
    signed = past(56, "returnface")["signed"]["errors"]
    # One stored bit shared between the three exact obligations on the
    # last four histories. Reading c last. On the other histories one
    # may disclose the chosen tolerance but cannot replay missed edits.
    sets = []
    for t in (0, 1, 2):
        ok = []
        for v in range(256):
            if all(
                not e[(v >> i) & 1]
                and (t < 1 or i & 2 == 0 or (v >> i) & 1 == int(i & 5 == 5))
                and (t < 2 or (v >> i) & 1 == int(i == 7))
                for i, e in enumerate(signed)
            ):
                ok.append(v)
        sets.append(ok)
    assert list(map(len, sets)) == [64, 16, 1]
    return {"trusted": keep, "actions": sets}

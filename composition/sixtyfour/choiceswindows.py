"""Commit every window while withholding the unrestricted placements."""

from collections import deque
from itertools import product

from ..sixtythree.choicespolicy import bits, fork, past
from ._write import emit


def solve(F, bills):
    P, good, _W, A, maps = F
    ordinary = next(
        (
            k
            for k, m in enumerate(maps)
            if all(b >> m[x] & 1 for b in bills for x in bits(b))
        ),
        None,
    )
    if ordinary is not None:
        return ["map", ordinary]
    N = len(P)
    fees = []
    for x in range(N):
        m = good
        for b in bills:
            if b >> x & 1:
                m &= b
        fees.append(m)
    base = tuple((1 << x) if good >> x & 1 else 0 for x in range(N))
    q = deque([(good, base, ())])
    safe = {good: [base]}
    visits = 0
    while q:
        D, R, path = q.popleft()
        if R not in safe[D]:
            continue
        visits += 1
        assert visits < 12000
        for a, w in enumerate(A):
            d = 0
            replies = []
            Nr = [sum(1 << j for j in bits(good) if w[j] & r) for r in R]
            for x in range(N):
                r = fees[x]
                if w[x] & D:
                    d |= 1 << x
                    for y in bits(w[x] & D):
                        r &= Nr[y]
                else:
                    r = 0
                replies.append(r)
            r = tuple(replies)
            newpath = (a, *path)
            if any(not (r[x] >> x & 1) for x in bits(good)):
                return [
                    "fail",
                    newpath,
                    next(x for x in bits(good) if not (r[x] >> x & 1)),
                    visits,
                ]
            family = safe.setdefault(d, [])
            if any(all(u & ~v == 0 for u, v in zip(t, r)) for t in family):
                continue
            family[:] = [
                t for t in family if not all(v & ~u == 0 for u, v in zip(t, r))
            ]
            family.append(r)
            q.append((d, r, newpath))
    return ["safe", visits, [[d, f] for d, f in sorted(safe.items())]]


def run():
    T, F = fork(3), fork(4)
    B = past(61, "choicesboxes")["forks"][1]["masks"]
    return {
        "small": [solve(T, [i]) for i in range(64)],
        "order": [
            solve(F, [b for b, u in zip(B, mask) if u])
            for mask in product((False, True), repeat=6)
        ],
        "extra": [solve(F, v) for v in ([77862], [4097], [77862, 4097])],
        "windows": F[2],
    }


if __name__ == "__main__":
    emit(run)

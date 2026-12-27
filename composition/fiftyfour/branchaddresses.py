"""Joint position price versus disclosure by separate successive senders."""

from collections import Counter, defaultdict
from itertools import permutations, product

from ._insertions import equal_price, multi
from .branchstates import literal


def direct(p, N, r, n, h):
    old = tuple(p**r * j for j in range(n))
    letters = [
        tuple(p**r * (j + p * k) for k in range(p ** (N - r - 1)))
        for j in range(n, n + h)
    ]
    seen = Counter()
    first = defaultdict(list)
    for S in permutations(letters, 2):
        for u, v in product(*S):
            key = literal(p, N, (*old, u, v))
            seen[key] += 1
            first[u].append(key)
    after = Counter(tuple(t) for t in first.values())
    now = Counter(literal(p, N, (*old, u)) for u in first)
    b = equal_price(p, N, r, n, n - 2, h, 2)
    assert len({len(set(t)) for t in first.values()}) == 1
    second = len(set(next(iter(first.values()))))
    assert len(after) * second == b["online"] and len(seen) == b["joint"]
    assert len(now) == equal_price(p, N, r, n, n - 2, h, 1)["online"]
    example = None
    for v in letters:
        for i, j in permutations(v, 2):
            if (
                literal(p, N, (*old, i)) == literal(p, N, (*old, j))
                and first[i] != first[j]
            ):
                k = next(
                    y
                    for A in letters
                    if A != v
                    for y in A
                    if literal(p, N, (*old, i, y)) != literal(p, N, (*old, j, y))
                )
                example = [i, j, k]
                break
        if example:
            break
    assert (example is None) == (len(now) == len(after))
    return {
        "q": p,
        "N": N,
        "r": r,
        "old": old,
        "h": h,
        "pairs": sum(seen.values()),
        "joint": len(seen),
        "separate": len(after) * second,
        "first_immediate": len(now),
        "first_reusable": len(after),
        "second": second,
        "witness": example,
    }


def run(times, inputs):
    result = [
        direct(*row)
        for row in (
            (5, 3, 1, 3, 2),
            (5, 4, 1, 3, 2),
            (5, 5, 2, 3, 2),
            (7, 3, 1, 4, 3),
            (7, 4, 1, 4, 2),
        )
    ]
    stages = []
    for q, r, n, w, h in ((7, 1, 4, 2, 3), (11, 1, 6, 5, 4), (13, 2, 7, 6, 5)):
        for N in range(r + 1, (n + h) * r + 2):
            base = equal_price(q, N, r, n, w, h, 0)
            for s in range(1, h + 1):
                g = equal_price(q, N, r, n, w, h, s)
                groups = [
                    tuple(j + q * k for k in range(min(n - 2, q ** (N - r - 1))))
                    for j in range(q - h, q)
                ]
                L = multi(q, N, r, n, groups, s)
                stages.append(
                    [
                        q,
                        r,
                        n,
                        w,
                        h,
                        N,
                        s,
                        base["states"],
                        g["states"],
                        g["histories"] // q ** L["block_log"],
                        g["joint"],
                        g["online"],
                    ]
                )
    return {
        "panels": result,
        "columns": "q r n available h N insertions current fixed_residue_representatives all_lifts joint separate",
        "stages": stages,
    }

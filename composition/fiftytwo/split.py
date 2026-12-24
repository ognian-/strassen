"""Minimum lift rank in each retained span. Factor only the rank-two winners."""

from collections import Counter

from ..fiftyone.split import run as prior
from ..fiftyone.split import src


def decompose(m):
    # Gaussian elimination by columns of the row factors.
    rows = [(m >> (9 * i)) & 511 for i in range(9)]
    factors = []
    for i, r in enumerate(rows):
        if r:
            bit = r & -r
            y = sum(1 << j for j, x in enumerate(rows) if x & bit)
            for j in range(i, len(rows)):
                if rows[j] & bit:
                    rows[j] ^= r
            factors.append((y, r))
    return factors


def run(times, inputs):
    result = []
    classes = {}
    proofs = []
    pool = set()

    def observe(states, v, goal, T):
        for t in states:
            assert len(t) == 13 and all(not x & v for x, _, _ in t)
            reps = {goal: 0}
            for i, (_, y, z) in enumerate(t):
                h = src.outer(y, z)
                reps.update({k ^ h: w | 1 << i for k, w in reps.items()})
            pool.update((0, y, z) for _, y, z in t)
            signature = frozenset(reps)
            if signature not in classes:
                p = Counter(len(decompose(q)) for q in reps)
                rank, (mask, Y, Z, Q) = minor(t, goal)
                assert rank == 3
                proofs.append(
                    [
                        mask,
                        Y,
                        Z,
                        Q,
                        min(
                            (q, w) for q, w in reps.items() if len(decompose(q)) == rank
                        ),
                    ]
                )
                classes[signature] = (len(classes), p)
            tag, hist = classes[signature]
            rank = min(hist)
            _, Y, Z, _, _ = proofs[tag]
            assert all(
                not normal(span(Y), y) or not normal(span(Z), z) for _, y, z in t
            )
            assert rank >= 2
            proof = None
            if rank == 2:
                for q, w in reps.items():
                    factors = decompose(q)
                    if len(factors) == rank:
                        u = [
                            (x | v * ((w >> i) & 1), y, z)
                            for i, (x, y, z) in enumerate(t)
                        ]
                        u.extend((v, y, z) for y, z in factors)
                        assert src.tensor(u) == src.tensor(T)
                        proof = [q, w, u]
                        break
                assert proof
            result.append([tag, rank, t, proof])
        common = shared(sorted(pool), goal)
        proofs.append(common)

    log = prior(times, inputs, observe)
    return {
        "control": log,
        "proofs": proofs,
        "types": result,
        "classes": [sorted(h.items()) for _, h in classes.values()],
    }


def normal(basis, x):
    for j in sorted(basis, reverse=True):
        if x >> j & 1:
            x ^= basis[j]
    return x


def span(xs):
    b = {}
    for x in xs:
        u = normal(b, x)
        if u:
            b[u.bit_length() - 1] = u
    return b


def minor(t, goal):
    rows = [(goal >> (9 * i)) & 511 for i in range(9)]
    highest = (0, None)
    for mask in range(1 << len(t)):
        left = span(y for i, (_, y, z) in enumerate(t) if mask >> i & 1)
        if 9 - len(left) <= highest[0]:
            continue
        right = span(z for i, (_, y, z) in enumerate(t) if not mask >> i & 1)
        if 9 - len(right) <= highest[0]:
            continue
        q = 0
        for i, r in enumerate(rows):
            q ^= src.outer(normal(left, 1 << i), normal(right, r))
        rank = len(decompose(q))
        if rank > highest[0]:
            highest = (rank, [mask, sorted(left.values()), sorted(right.values()), q])
        if rank == 3:
            break
    return highest


def shared(t, goal):
    rows = [(goal >> (9 * i)) & 511 for i in range(9)]
    seen = set()
    high = [0]

    def visit(left, right):
        key = tuple(tuple(normal(g, 1 << i) for i in range(9)) for g in (left, right))
        if key in seen:
            return
        seen.add(key)
        q = 0
        for i, r in enumerate(rows):
            q ^= src.outer(key[0][i], normal(right, r))
        rank = len(decompose(q))
        if rank <= high[0]:
            return
        for _, y, z in t:
            if normal(left, y) and normal(right, z):
                visit(span([*left.values(), y]), right)
                visit(left, span([*right.values(), z]))
                return
        high[:] = [rank, sorted(left.values()), sorted(right.values()), q]

    visit({}, {})
    return [len(t), len(seen), high]

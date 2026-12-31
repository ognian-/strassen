"""Rank equality on two or more slots at once."""

from functools import lru_cache


def restrictions(T, masks, slots, choices):
    # A saturated scalar decomposition A=UV^t satisfies V^t A^- U = I.
    # Register intersections as masks on the actual finite candidate domains.
    pools = [choices[s] for s in slots]

    @lru_cache(None)
    def orthogonal(s, i, a):
        return sum(
            1 << j for j, z in enumerate(choices[s]) if not ((z[i] & a).bit_count() % 2)
        )

    @lru_cache(None)
    def neighbors(s, t, v):
        b = (1 << len(choices[t])) - 1
        u, w = v
        for q in set(masks[s]) & set(masks[t]):
            b &= orthogonal(t, 1, T[q][1][u]) & orthogonal(t, 0, T[q][2][w])
        return b

    def few(S):
        while S:
            bit = S & -S
            S ^= bit
            yield bit.bit_length() - 1

    def fit(S, i, x):
        return [
            v if i == j else v & neighbors(slots[i], slots[j], pools[i][x])
            for j, v in enumerate(S)
        ]

    full = [(1 << len(p)) - 1 for p in pools]
    S = full.copy()
    changes = []
    while all(S):
        old = S.copy()
        for i, v in enumerate(S):
            S[i] = sum(1 << x for x in few(v) if all(fit(S, i, x)))
        if S == old:
            break
        changes.append([a.bit_count() for a in S])

    # A zero tally excludes all assignments. Include a cap to avoid
    # mistaking an unscheduled search for a proof of non-existence.
    nodes = 0
    cap = 5000

    def visit(A, B):
        nonlocal nodes
        nodes += 1
        if not A:
            return [B]
        i = min(A, key=lambda j: B[j].bit_count())
        for x in few(B[i]):
            D = fit(B, i, x)
            if all(D):
                D[i] = 1 << x
                r = visit(A - {i}, D)
                if r:
                    return r
                if nodes >= cap:
                    return "incomplete"
        return None

    w = visit(set(range(len(S))), S) if all(S) else None
    if isinstance(w, list):
        w = [
            [s, *pools[i][u.bit_length() - 1]]
            for i, (s, u) in enumerate(zip(slots, w[0]))
        ]
    return {"changes": changes, "nodes": nodes, "example": w}

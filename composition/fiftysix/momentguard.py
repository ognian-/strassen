"""Protecting the same physical Hasse digit trees before or after a prior change."""

from functools import cache

from ..fiftyfive.momentreads import JOINT, ORDER, encode, family, past, registers


def move(X, U, q):
    return (X & q) | U, U & q


def protect(A, prior, goal, tree, fault):
    N = len(goal)
    ones = (1 << N) - 1
    levels = sorted(set(goal))
    masks = [sum(1 << j for j, y in enumerate(goal) if y == x) for x in levels]
    persistent = fault == "persistent"
    noisy = fault != "clean"

    @cache
    def names(X):
        return tuple(j for j, m in enumerate(masks) if X & m)

    @cache
    def allowed(X, U, d):
        return len(names(X)) + d * len(names(U)) <= 1 << d

    def queries(X, pos, budget):
        # Constant earlier digits can be simulated as true. They are still paid.
        seen = set()
        for i, col in enumerate(A):
            q = pos[i]
            if noisy and not persistent:
                for j in range(q):
                    v = X & col[j]
                    if v and v != X and v not in seen:
                        seen.add(v)
                        yield i, j, 1, pos
            for j in range(q, min(q + budget, len(col))):
                v = X & col[j]
                if v and v != X:
                    yield i, j, j + 1 - q, pos[:i] + (j + 1,) + pos[i + 1 :]
                    break

    @cache
    def solve(X, U, pos, d):
        if len(names(X)) == 1:
            return (names(X)[0],)
        if not allowed(X, U, d):
            return None
        candidates = []
        for i, j, cost, nextpos in queries(X, pos, d):
            q = A[i][j]
            l, r = move(X, U, ~q), move(X, U, q)
            if allowed(*l, d - cost) and allowed(*r, d - cost):
                candidates.append(
                    (cost, max(l[0].bit_count(), r[0].bit_count()), i, j, l, r, nextpos)
                )
        for cost, _, i, j, l, r, nextpos in sorted(candidates):
            x = solve(*l, nextpos, d - cost)
            if x:
                y = solve(*r, nextpos, d - cost)
                if y:
                    return (i, j, x, y)
        return None

    starts = []

    def visit(X, U, pos, T):
        # Prune whenever the clean branch identifies every requested symbol.
        N = U if noisy else X
        assert N
        if len(names(N)) == 1:
            for d in range(1 + sum(map(len, A))):
                z = solve(X, U, pos, d)
                if z:
                    starts.append([sum(pos), X, U, d])
                    return z
            raise AssertionError("all physical digits insufficient")
        i, c, l, r = T
        assert c == 1
        j = pos[i]
        p = pos[:i] + (j + 1,) + pos[i + 1 :]
        q = A[i][j]
        return (i, j, visit(*move(X, U, ~q), p, l), visit(*move(X, U, q), p, r))

    root = visit(ones, ones if noisy else 0, (0,) * len(A), tree)
    peak = max(a + d for a, x, u, d in starts)
    checks = charged = worst = 0

    def replay(w, T, pos, can, spent):
        nonlocal checks, worst
        if len(T) == 1:
            assert levels[T[0]] == goal[w]
            checks += 1
            worst = max(worst, spent)
            return spent
        i, j, l, r = T
        nextpos = pos.copy()
        q = pos[i]
        assert not persistent or j >= q
        nextpos[i] = max(j + 1, q)
        extra = max(1, j + 1 - q)
        # Repeated bits can only occur under the transient model.
        v = A[i][j] >> w & 1
        out = replay(w, (l, r)[v], nextpos, can, spent + extra)
        if can:
            for h in range(min(j, q), j + 1):
                replay(
                    w, (r, l)[v] if h == j else (l, r)[v], nextpos, False, spent + extra
                )
        return out

    for w in range(N):
        charged += prior[w] * replay(w, root, [0] * len(A), noisy, 0)
    assert peak == worst
    return [peak, charged, checks, starts, root]


def run(times, inputs):
    result = {}
    for s, src in past(55, "momentreads").items():
        W, priors, books = family(s)
        assert books == src["books"] and s in (JOINT, ORDER)
        A = [encode(v) for v in registers(W).values()]
        full = src["costs"]["both"]
        out = {}
        for name, which, label, sign in (
            ("plus", "joint", books[1], 1),
            ("minus", "joint", books[2], 2),
            ("late", "joint", tuple(zip(*books[1:], strict=True)), 0),
            ("all", "joint", tuple(zip(*books, strict=True)), 0),
            ("fresh+", "plus", books[1], 1),
            ("fresh-", "minus", books[2], 2),
        ):
            T = full[which][1][-1]
            out[name] = {
                f: protect(A, priors[sign], label, T, f)
                for f in ("clean", "transient", "persistent")
            }
        result[s] = out
    return result

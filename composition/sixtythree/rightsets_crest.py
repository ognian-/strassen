"""Reaching a paid peak in the exact minimum possible number of traversals."""

from functools import cache

from ..sixty.rightsets_matrix import Board, read
from ._write import emit


def endpoints(a, b):
    A = tuple(range(a, b + 1))
    return A, (b, *A[1:-1], a)


def step(w, j):
    return (*w[:j], w[j + 1], w[j], *w[j + 2 :])


def run_case(board, a, b, K, h, upper, cap=5000):
    A, B = endpoints(a, b)
    # A and B have identical background order.
    letter = board.order
    n = len(A)
    m = 2 * (b - a) - 1
    D = m + 2 * K
    base = board.cut(letter[:a])

    @cache
    def legal(prefix, x, y):
        x, y = letter[x], letter[y]
        v = 32 + 2 * ((x < 16) + (y < 16))
        return any(
            v + (prefix ^ u ^ w).bit_count() <= h
            for u in board.moves[x]
            for w in board.moves[y]
        )

    def allowed(w, i):
        pre = base
        for t in w[:i]:
            pre ^= board.star[letter[t]]
        return legal(pre, w[i], w[i + 1])

    targets = {q: {v: t for t, v in enumerate(X)} for q, X in enumerate((A, B))}
    marked = {a, b}

    @cache
    def leg(side, w):
        nonlocal stop
        if leg.cache_info().currsize > cap:
            stop = True
            return None
        goal = (A, B)[side]
        if w == goal:
            return (0, ())
        R = targets[side]
        best = None
        background = tuple(p for p in w if p not in marked)
        clean = background == A[1:-1]
        for j in range(n - 1):
            if R[w[j]] <= R[w[j + 1]] or not allowed(w, j):
                continue
            u = leg(side, step(w, j))
            if u is None:
                continue
            t, v = u
            best = max(best or (0, ()), (t + clean, (a + j, *v)))
        return best

    # Start on B. Explore the two-predecessor relaxation up to its first
    # compulsory K event. At that event the internal ordering is forced.
    todo = [(B, 0)]
    visited = {B}
    hits = 0
    witnesses = {}
    stop = False
    for w, c in todo:
        if len(todo) + leg.cache_info().currsize > cap:
            stop = True
            break
        for x, d in ((b, 1), (a, -1)):
            i = w.index(x)
            j = i + d
            if j < 0 or j >= n:
                continue
            if w[j] in marked:
                if x != b or not allowed(w, i):
                    continue
                z = step(w, i)
                if z not in visited:
                    visited.add(z)
                    todo.append((z, c))
                continue
            for r in range(j, j + d * (1 + K - c), d):
                if not 0 <= r < n or w[r] in marked:
                    break
                y = w[r]
                if r > j:
                    p = w[:j] + (y,) + w[j:r] + w[r + 1 :]
                elif r < j:
                    p = w[:r] + w[r + 1 : j + 1] + (y,) + w[j + 1 :]
                else:
                    p = w
                t = min(i, j)
                if not allowed(p, t):
                    continue
                z = step(p, t)
                peak = c + abs(j - r)
                if peak == K:
                    hits += 1
                    back = leg(1, p)
                    if back is None:
                        continue
                    start = leg(0, z)
                    if start is None:
                        continue
                    L = start[0] + 1
                    R = D - back[0] - 1
                    route = list(reversed(start[1])) + [a + t] + list(back[1])
                    assert len(route) == D
                    witnesses.setdefault((L, R), route)
                    continue
                while (
                    0 <= i - d < n
                    and z[i - d] not in marked
                    and d * (z[i - d] - z[i]) > 0
                ):
                    z = step(z, min(i, i - d))
                    peak -= 1
                    i -= d
                i = w.index(x)
                if z not in visited:
                    visited.add(z)
                    todo.append((z, peak))
    if A in visited:
        return None

    def clean_depth(side):
        R = targets[1 - side]
        F = {(A, B)[side]}
        t = -1
        while F:
            t += 1
            F = {
                step(w, j)
                for w in F
                for j in range(n - 1)
                if R[w[j]] > R[w[j + 1]] and allowed(w, j)
            }
        return t

    inner = []
    if upper == D or witnesses:
        inner = list(range(clean_depth(0) + 1, D - clean_depth(1)))
    # For each event, latest clean from A and latest clean from B can be
    # attained independently on the two halves.
    orders = []
    for (l, r), moves in sorted(witnesses.items(), key=lambda z: (z[0][1], -z[0][0])):
        w = A
        dirty = []
        for t, u in enumerate(moves, 1):
            assert allowed(w, u - a)
            w = step(w, u - a)
            if tuple(p for p in w if p not in marked) != A[1:-1]:
                dirty.append(t)
        assert w == B and dirty == list(range(l, r + 1))
        if not orders or orders[-1][1] < l:
            orders.append([l, r, moves])
    if not stop and upper == D:
        assert witnesses
    forced = []
    if witnesses:
        forced = list(
            range(max(l for l, r in witnesses), min(r for l, r in witnesses) + 1)
        )
    if witnesses:
        assert set(inner) <= set(forced)
    return {
        "inner": inner,
        "pair": [a, b],
        "fee": h,
        "radius": K,
        "previous": upper,
        "limit": D,
        "frontier": len(todo),
        "legs": leg.cache_info().currsize,
        "events": hits,
        "complete": not stop,
        "panel": orders,
        "intervals": sorted(witnesses),
        "forced": forced,
    }


def run():
    old = read("rightsets_routes", 61)
    allrows = read("rightsets_announced", 62)["rows"]
    bank = {(i, j): (k, h, d) for i, j, k, h, d in old["controls"]["radii"]}
    bank.update(
        {(v["i"], v["j"]): (v["k"], v["h"], len(v["moves"])) for v in old["resolved"]}
    )
    b = Board()
    tests = []
    for i, j, h, d, q, offset, _, prior in allrows:
        if (i, j) not in bank:
            continue
        k, H, u = bank[i, j]
        if not k or (k > 5 and u > 2 * (j - i + k) - 1):
            continue
        r = run_case(b, i, j, k, H, u)
        if r is None:
            assert q >= 0
            continue
        if q >= 0 and r["complete"]:
            assert bool(r["intervals"]) == (k == q)
            if r["intervals"]:
                assert r["forced"] == prior
        if q < 0:
            print(
                i,
                j,
                r["complete"],
                r["frontier"],
                r["legs"],
                len(r["panel"]),
                flush=True,
            )
        tests.append(r)
    return {"tests": tests}


if __name__ == "__main__":
    emit(run)

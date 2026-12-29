"""Prices of live readings on the signed parity circuits."""

from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from math import factorial

from ..fortyseven.common import get
from .stallring import double, turns

REQUIRES = ("stallring",)


def drivers(r):
    return [(0, *x) for x in product(range(2), repeat=r - 1)]


def disagreements(words):
    # One bit per physical repayment slot. The initial and final
    # live pairs are fixed, and intermediate joins have one state.
    all0 = set()
    for i, w in enumerate(words):
        for v in words[:i]:
            all0.add(
                sum(1 << j for j, (x, y) in enumerate(zip(v, w, strict=True)) if x != y)
            )
    small = []
    for d in sorted(all0, key=lambda v: (v.bit_count(), v)):
        if all(d & p != p for p in small):
            small.append(d)
    return small, len(all0)


def bits(n):
    while n:
        k = n & -n
        yield k.bit_length() - 1
        n -= k


def minimum(small, loss):
    # Failures are reported at the slot itself. A fixed list must
    # include at least 1+loss hits of every minimal disagreement.
    @cache
    def visit(demand):
        if not demand:
            return 0
        q = demand[0]
        best = None
        for picks in combinations(bits(q[1]), q[0]):
            mask = sum(1 << j for j in picks)
            child = []
            for u, d in demand:
                k = u - (mask & d).bit_count()
                if k > 0:
                    child.append((k, d & ~mask))
            child.sort(key=lambda t: (t[1].bit_count() - t[0], t))
            narrow = []
            for k, d in child:
                if all(t < k or d & y != y for t, y in narrow):
                    narrow.append((k, d))
            x = mask | visit(tuple(narrow))
            if best is None or x.bit_count() < best.bit_count():
                best = x
        assert best is not None
        return best

    v = visit(tuple((loss + 1, d) for d in small))
    assert all((d & v).bit_count() > loss for d in small)
    return list(bits(v)), visit.cache_info().currsize


def adaptive(words, n):
    offset = len(words[0])
    M = len(words)
    cells = []
    for j in range(offset):
        D = Counter()
        for i, row in enumerate(words):
            D[row[j]] |= 1 << i
        cells.append(tuple(D.values()))
    INF = offset + 3

    @cache
    def go(mask, start, loss):
        if not mask & (mask - 1):
            return 0, -1
        best = (INF, -1)
        for t in range(start, len(cells)):
            rest = [z & mask for z in cells[t] if z & mask]
            if len(rest) < 2:
                continue
            worst = go(mask, t + 1, loss - 1)[0] if loss else 0
            if worst >= best[0] - 1:
                continue
            for j in sorted(rest, key=int.bit_count, reverse=True):
                worst = max(worst, go(j, t + 1, loss)[0])
                if worst >= best[0] - 1:
                    break
            if worst < best[0] - 1:
                best = (1 + worst, t)
        return best

    root = (1 << M) - 1
    price = go(root, 0, n)
    assert price[0] < INF
    trace = []

    def replay(mask, start, loss):
        if not mask & (mask - 1):
            return 0
        p, s = go(mask, start, loss)
        trace.append((mask, s, loss))
        v = [replay(m & mask, s + 1, loss) for m in cells[s] if m & mask]
        if loss:
            v.append(replay(mask, s + 1, loss - 1))
        assert p == 1 + max(v)
        return p

    replay(root, 0, n)
    return [*price, len(set(trace)), go.cache_info().currsize]


def trial(r):
    controls = drivers(r)
    W = [double(r, p) for p in controls]
    assert len(set(W)) == len(W)
    assert all(
        len(set(tuple(v[:i] + v[i + 1 :]) for v in map(turns, controls))) == len(W)
        for i in range(r)
    )
    small, n = disagreements(W)
    adjacent = []
    for a, b in combinations(range(len(W)), 2):
        bad = [
            j
            for j, (u, v) in enumerate(zip(controls[a], controls[b], strict=True))
            if u != v
        ]
        if (
            len(bad) == 2
            and bad[0] + 1 == bad[1]
            and sum(controls[a]) == sum(controls[b])
        ):
            adjacent.append(
                sum(
                    1 << j
                    for j, (x, y) in enumerate(zip(W[a], W[b], strict=True))
                    if x != y
                )
            )
    mandatory = set(swap_windows(r))
    assert mandatory.issubset(small)
    compact = {((1 << (r + 2)) - 1) << (2 * i) for i in range(1, r)}
    assert (mandatory | compact).issubset(small)
    extra = sorted(set(small) - mandatory - compact)
    fixed = (
        sum(1 << (2 * i) for i in range(1, r)),
        sum(1 << (2 * i + 1) for i in range(1, r)),
    )
    assert not (fixed[0] & fixed[1]) and all((v & d) for v in fixed for d in small)
    return {
        "r": r,
        "pairs": n,
        "minimal": len(small),
        "weights": sorted(Counter(d.bit_count() for d in small).items()),
        "adjacent": len(set(adjacent) & set(small)),
        "extra": [list(bits(k)) for k in extra],
        "plans": [[minimum(small, l), adaptive(W, l)] for l in (0, 1)],
    }


def unfreeze(r):
    # Matching at the common detour is now an arbitrary permutation.
    H = Counter()
    for a in product(range(2), repeat=r):
        for q in permutations(range(r)):
            # An exit from i is direct (0) or through the detour (1).
            seen = set()
            u = (0, 0)
            while u not in seen:
                seen.add(u)
                i, x = u
                i = q[i] if x else (i + 1) % r
                u = i, x ^ a[i]
            assert u == (0, 0)
            if len(seen) == 2 * r:
                H[a] += 1
    assert (
        (0,) * r not in H
        and len(H) == 2**r - 1
        and set(H.values()) == {factorial(r - 1)}
    )
    return [r, H.total(), factorial(3 * r - 2) // (factorial(r) * 2 ** (r - 2)), len(H)]


def swap_windows(r):
    for i in range(1, r - 1):
        for a in range(i + 1, 2 * i + 1):
            for c in range(r + 2 * i + 2, 2 * r + i + 1):
                yield (3 << a) | (3 << c)


def double_charge(r):
    h = (3 * r - 2) // 2
    key = set(swap_windows(r))
    starts = list(range(2, 2 * h + 1, 2))
    hits = Counter()
    for i, a in enumerate(starts):
        b = starts[(i + h // 2) % h]
        assert (3 << a) | (3 << b) in key
        hits.update([a, a + 1, b, b + 1])
    assert len(hits) == 2 * h and set(hits.values()) == {2}
    return [r, h]


def run(times, inputs):
    assert min(t["arity"] for t in get("stallring", inputs)["contests"]) >= 8
    return {
        "bills": [trial(i) for i in range(3, 10)],
        "charges": [double_charge(r) for r in range(8, 45)],
        "release": [unfreeze(i) for i in range(3, 7)],
    }

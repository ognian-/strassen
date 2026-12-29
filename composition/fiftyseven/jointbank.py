"""Minimum total cost on four dates and checks of both unbounded families."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftysix import interfaces as I


def labelled(k, side=0):
    if k == 1:
        return "4"
    if k == 2:
        return "2422422424"
    u = I.normal(k)[side]
    j = 4 + 2 * side
    assert u[j : j + 15] == "1s1s2s1s1s1s2s1"
    word = I.lift(I.reverse(u[j + 15 :]) + "1" + I.reverse(u[:j]))
    assert len(word) == 10 * k - 14 + 4 * side
    return word


def separate(k):
    return 1 if k == 1 else 10 if k == 2 else 10 * k - 14


def hidden(k):
    return (2 * k + 1) // 3


def cost(blob):
    return len(blob), sum(map(len, blob)), max(map(len, blob), default=0)


def verify_bank(H, secret):
    bank = []
    for k in range(H, 0, -3):
        bank.append(labelled(k))
        if k >= 3 and secret:
            bank.append(labelled(k, 1))
    candidates = [I.product(s) for j in range(1, H + 1) for s in I.header(j)]
    tags = [[] for i in candidates]
    for w in bank:
        U = I.product(w)
        for t, src in zip(tags, candidates, strict=True):
            t.append(I.phase(I.multiply(src, U)))
    assert all(tags[2 * i] != tags[2 * i + 1] for i in range(H))
    assert len(bank) == (hidden(H) if secret else (H + 2) // 3)
    if secret:
        assert len(set(map(tuple, tags))) == 2 * H
    return bank


def visit(w, t, n):
    yield w, t
    if n == 0:
        return
    yield w + "4", I.extend(t, "4")
    yield from visit(w + "2", I.extend(t, "2"), n - 1)
    if n >= 3:
        yield from visit(
            w + "242", I.extend(I.extend(I.extend(t, "2"), "4"), "2"), n - 3
        )


def columns(cap=33):
    # Every projective normal form with a shortest lift under this budget.
    reps = {}
    hist = Counter()
    for i in (0, 1):
        for w, U in visit("4" * i, I.product("4" * i), cap - i):
            n = len(w)
            hist[n] += 1
            a, b, c, d = U
            f, g = 5 * a + 4 * c + b + d, 6 * a - c + b
            p = q = a + c + d
            if min(abs(f), abs(g)) > 2 and abs(p) < 4 * min(abs(f), abs(g)):
                continue
            flags = []
            for j in range(1, 5):
                if min(abs(f), abs(g)) <= 2:
                    flags.append(j)
                p, f, q, g = f, 5 * f - p, g, 5 * g - q
            if not flags:
                continue
            t = phase_key(U, 4)
            if t not in reps or (n, w) < reps[t]:
                reps[t] = (n, w)
    return dict(sorted(hist.items())), sorted((n, w, p) for p, (n, w) in reps.items())


def phase_key(U, H):
    phases = [
        I.phase(I.multiply(I.product(v), U))
        for j in range(1, H + 1)
        for v in I.header(j)
    ]
    return tuple(phases.index(t) for t in phases)


def optimum(cols, h, secret):
    pairs = [
        (i, j) for i, j in combinations(range(2 * h), 2) if secret or i // 2 == j // 2
    ]
    allbits = (1 << len(pairs)) - 1
    best = {}
    for n, w, t in cols:
        M = sum(1 << l for l, (i, j) in enumerate(pairs) if t[i] != t[j])
        if M and M not in best:
            best[M] = (n, w)
    candidates = sorted((n, m, w) for m, (n, w) in best.items())
    ans = []
    for limit in sorted({n for n, m, w in candidates}):
        reduced = [(n, m, w) for n, m, w in candidates if n <= limit]

        @cache
        def extend(goal, reduced=tuple(reduced)):
            if not goal:
                return [(0, 0, ())]
            first = goal & -goal
            menu = {}
            for n, m, w in reduced:
                if not (first & m):
                    continue
                for a, p, path in extend(goal & ~m, reduced):
                    v = (p + n, (w, *path))
                    menu[a + 1] = min(menu.get(a + 1, v), v)
            out = []
            for k, (p, v) in sorted(menu.items()):
                if not out or p < out[-1][1]:
                    out.append((k, p, v))
            return out

        result = extend(allbits, tuple(reduced))
        if result and (
            not ans
            or [(a, p) for a, p, _ in result] != [(a, p) for a, p, _ in ans[-1][1]]
        ):
            ans.append([limit, result])
        extend.cache_clear()
    return ans


def large():
    out = []
    for k in (*range(1, 19), 24, 43, 64):
        banks = [verify_bank(k, s) for s in (False, True)]
        low = sum(
            (separate(j) - (separate(j - 1) if j >= 2 else 0)) * hidden(k - j + 1)
            for j in range(1, k + 1)
        )
        assert low <= cost(banks[1])[1]
        if k <= 12:
            for w in banks[1]:
                assert I.test_word(w) == I.product(w)
        out.append([k, *map(cost, banks), low])
    return out


def run(times, inputs):
    hist, cols = columns()
    opt = [[h, *(optimum(cols, h, t) for t in (False, True))] for h in range(1, 5)]
    return {"visits": hist, "columns": cols, "optimal": opt, "large": large()}

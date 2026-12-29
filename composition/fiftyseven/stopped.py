"""Resuming a synchronous walk from its first, possibly erroneous, verdict."""

from collections import Counter, defaultdict
from functools import cache
from itertools import product

from ..fortyseven.common import get
from .missed import truth

REQUIRES = ("freecut",)


def trace(s, q, loss=None):
    called = [0] * 3
    yes = [[], [], []]

    def move(i):
        called[i] += 1
        if called[i] % s[i] or (i, called[i]) == loss:
            return False
        yes[i].append(called[i])
        return True

    i = 0
    while True:
        x = move(i)
        r = move(2)
        if q:
            if x and move(1):
                ans = r
                break
            if r:
                ans = False
                break
        elif r or (x and i):
            ans = i and x and r
            break
        elif x:
            i = 1
    return tuple(called), tuple(map(tuple, yes)), int(ans)


def nextflag(t, n):
    return n - t % n


def fees(q):
    @cache
    def solve(c, X, home):
        same = len({truth(s)[q] for s in X}) == 1
        if same and not home:
            return 0
        prices = []
        quiet = 0
        for i in range(3):
            periods = {s[i] for s in X}
            arrivals = {nextflag(c[i], n) for n in periods}
            if quiet is not None and any(c[i] % n for n in periods):
                if len(arrivals) == 1:
                    quiet += min(arrivals)
                else:
                    quiet = None
            if len(periods) == 1:
                continue
            d = min(arrivals)
            if len(arrivals) == 1:
                d += min(periods)
            u = (*c[:i], c[i] + d, *c[i + 1 :])
            pos = tuple(s for s in X if not u[i] % s[i])
            neg = tuple(s for s in X if u[i] % s[i])
            assert pos and neg
            prices.append(d + max(solve(u, pos, home), solve(u, neg, home)))
        if same and quiet is not None:
            prices.append(quiet)
        return min(prices)

    return solve


def classify(V, q):
    clear, late, known = (defaultdict(set) for _ in range(3))
    zeros = 0
    errors = 0
    for s in product(V, repeat=3):
        c, h, out = w = trace(s, q)
        assert out == truth(s)[q]
        clear[w].add(s)
        zeros += sum(c) - sum(map(len, h))
        for i, row in enumerate(h):
            for d in row:
                y = trace(s, q, (i, d))
                errors += y[-1] != out
                late[y].add(s)
                known[y, i, d].add(s)
    maybe = {w: v | clear.get(w, set()) for w, v in late.items()}
    for w in clear.keys() - late.keys():
        maybe[w] = clear[w]
    # Indicated zero with an unchanged run. Every past action with a
    # zero is a different possible location, but no other price changes.
    left = Counter({w: sum(w[0]) - sum(map(len, w[1])) for w in clear})
    for (w, i, d), v in known.items():
        if w in clear:
            assert d <= w[0][i] and d not in w[1][i]
            left[w] -= 1
            v.update(clear[w])
    assert min(left.values()) >= 0
    at = sum(map(len, late.values()))
    assert at + len(V) ** 3 == sum(map(len, maybe.values()))
    assert at + zeros == sum(map(len, known.values())) + sum(
        k * len(clear[w]) for w, k in left.items()
    )
    return errors, clear, late, maybe, known, left


def board(V, q):
    errors, clear, late, maybe, known, left = classify(V, q)
    solve = fees(q)

    def report(entries):
        counts = Counter()
        changes = Counter()
        ex = {}
        peak = [0] * 3
        hits = 0
        for (c, h, answer), v, extra, weight in entries:
            if not weight:
                continue
            X = tuple(sorted(v))
            a, b = [solve(c, X, paid) for paid in (False, True)]
            z = solve((0, 0, 0), X, False)
            assert a <= b and a <= 2 * z
            counts[a, b, z] += weight
            hits += len(X) * weight
            for i, f in enumerate((a, b, z)):
                peak[i] = max(peak[i], f)
            change = 0 if a == z else 1 if a > z else -1
            changes[change] += weight
            if change and (
                change not in ex
                or (abs(a - z), -len(X)) > (ex[change][0], -len(ex[change][-1]))
            ):
                ex[change] = [abs(a - z), a, b, z, c, h, answer, extra, X]
        return {
            "records": sum(counts.values()),
            "histories": hits,
            "ambiguous": sum(x for (a, _, _), x in counts.items() if a),
            "sums": [sum(k[j] * m for k, m in counts.items()) for j in range(3)],
            "peaks": peak,
            "effect": [changes[z] for z in (-1, 0, 1)],
            "gaps": [ex.get(k) for k in (-1, 1)],
        }

    def indicated():
        for (w, i, d), v in sorted(known.items()):
            yield w, v, (i, d), 1
        for w, n in left.items():
            yield w, clear[w], None, n

    return {
        "operation": q,
        "errors": errors,
        "missed": report((w, G, None, 1) for w, G in sorted(late.items())),
        "optional": report((w, G, None, 1) for w, G in sorted(maybe.items())),
        "erased": report(indicated()),
    }


def run(times, inputs):
    results = []
    for z in get("freecut", inputs):
        for q in range(2):
            row = board(z["layers"], q)
            assert 2 * row["errors"] == sum(
                n for t, _, x, y, n in z["misses"] if q == t and x != y
            )
            results.append(dict(size=z["size"], **row))
    return results

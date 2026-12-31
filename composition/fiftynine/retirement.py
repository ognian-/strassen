"""One query, two deadlines, and physical keys with dependent ancestor loss."""

from functools import cache
from itertools import combinations, product
from random import Random

from ..fiftyeight.choicesoffset import compare, move, rank
from ..fiftysix import markerdates as marker
from ._retirement_union import run as stocks


def derivative(fees, K, Q):
    # Keep linear forms with gradients. Reject every accidental tie,
    # including a non-unique final price if its alternative slopes differ.
    p = len(K) - 1
    n = len(fees)
    D = [(i * p * Q, (0,) * n) for i in range(n + 3)]

    def step(a, l):
        out = [D[0]]
        for i in range(1, len(D)):
            opts = []
            for j in range(p + 1):
                u, x = D[i]
                v, y = D[i - 1]
                v += j * Q
                c = K[-1] - K[p - j]
                r = min(u, v)
                for w, z in ((u, x), (v, y)):
                    if w == r:
                        g = list(z)
                        if l < n:
                            g[l] -= c
                        opts.append((r - c * a, tuple(g)))
                        if u != v:
                            break
            v, g = max(opts)
            if any(k == v and h != g for k, h in opts):
                return None
            out.append((v, g))
        return out

    for i, a in enumerate(fees):
        D = step(a, i)
        if D is None:
            return None
    d = step(1, n)
    if d is None:
        return None
    b = [list(g) for v, g in D]
    after = [list(g) for v, g in d]
    if b != after:
        return None
    rows = rank(list(zip(*b, strict=True)))
    return {
        "columns": rank(b),
        "rows": rows,
        "slopes": [b[i] for i in rows],
        "fees": fees,
        "deficits": [v for v, g in D],
        "offsets": compare(K, fees, Q),
    }


def peaks():
    rows = []
    for q, plan in (
        (3, [1, 1, 2, 2, 1, 2, 3, 2, 3, 1, 2, 2, 1, 4, 2, 1]),
        (4, [2, 3, 2, 2, 2, 1, 2, 2, 3, 2, 3, 4, 2, 3, 2, 2, 2, 3, 1, 2, 1]),
    ):
        K = [3 * j // 2 for j in range(2 * q + 1)]
        rng = Random(601)
        track = []
        for style in ("triangle", "star"):
            if style == "star":
                K = [2 * min(j, q) + max(0, j - q) for j in range(2 * q + 1)]
            for j in range(50):
                fees = [v * 997 // 7 + rng.randrange(-8, 9) for v in plan]
                if style == "star" and j > 0:
                    fees = [rng.randrange(10, 365) for k in range(20)]
                x = [0] * (2 * q)
                for a in fees:
                    x = move(x, a, K, 997)
                d = sum(v % 997 != 0 for v in x)
                if track and d <= track[-1][0]:
                    continue
                D = derivative(fees, K, 997)
                if D and (not track or len(D["rows"]) > track[-1][0]):
                    track.append([len(D["rows"]), D])
                    if len(D["rows"]) == 2 * q:
                        break
            rows.append([q, style, K, track[-1]])
            track = []
    return rows


def physical():
    from ..fiftyfour._seams import Physical, boards

    records = []

    def save(sets, tags, p, *args):
        records.append((tags[:2], p))
        return [0, 0, 0]

    assert len(boards({}, None, solver=save)) == 144
    out = []
    for i in range(0, len(records), 18):
        A = Physical(*records[i], {})
        keys = sorted(A.options)
        if len(keys) != 3:
            continue
        profiles = []
        for k in range(4):
            for held in combinations(keys, k):
                ready = tuple((j, A.T[1][j]) for j in held)
                at = (held, ready)
                fresh, price, missing = A.advance(0, 0, at, held, ())
                if fresh != at:
                    continue
                assert not price and not missing
                by = {}
                for d in (1, 2, 3):
                    for loss in combinations(keys, d):
                        (_, alive), cost, missing = A.advance(0, 0, at, held, loss)
                        assert not cost and not missing
                        by[loss] = k - len(alive)
                profiles.append([held, list(by.values())])
        caps = []
        for menu in ((0, 1, 2), (3, 4, 5), (3, 4), (3, 5), (4, 5), (6,)):
            caps.append(
                [
                    list(menu),
                    [
                        max(
                            len(h)
                            for h, row in profiles
                            if max(row[k] for k in menu) <= j
                        )
                        for j in range(4)
                    ],
                ]
            )
        out.append([i, keys, profiles, caps])
    return out


def majority(m):
    D = marker.deadlines(
        marker.family(m)[m:] + marker.family(m)[:m], 100 * m, 1, 2 * m + 1
    )
    sizes = Counter()
    for i, bad in product(range(2 * m), range(4)):
        word = [(i < m) ^ (j == bad) for j in (1, 2, 3)]
        t = 2 if word[0] == word[1] else 3
        act = (0 if t == 2 else 2) if sum(word) > 1 else 1
        assert D[i][act] >= t and (act != 2 or bad in (1, 2))
        if bad <= t:
            sizes[t] += 1
    return [m, sorted(sizes.items()), 2 * m, 6 * m]


from collections import Counter


def chains(D, h):
    """Dominance-ordered counts for each chain of deadline triples."""
    Q = []
    for x in sorted(D):
        for chain in Q:
            if all(a <= b for a, b in zip(chain[-1], x, strict=True)):
                chain.append(x)
                break
        else:
            Q.append([x])

    def pay(T, t):
        return any(all(x[j] >= t for x in T) for j in (0, 1))

    @cache
    def exact(T, t):
        if not T:
            return False
        for end in range(t, min(h + 1, t + len(T))):
            for j in range(3):
                forced = sorted(max(x) for x in T if x[j] < end)
                if len(forced) <= end - t and all(
                    u >= t + j for j, u in enumerate(forced, 1)
                ):
                    return True
        return False

    @cache
    def solve(pos):
        C = [x for (p, q), s in zip(pos, Q, strict=True) for x in s[q:]]
        L = [x for (p, q), s in zip(pos, Q, strict=True) for x in s[p:q]]
        t = sum(a + b for a, b in pos)
        if not C:
            return exact(tuple(L), t)
        if pay(C + L, t):
            return True
        if t >= h:
            return False
        for i, ((p, q), s) in enumerate(zip(pos, Q, strict=True)):
            ready = q < len(s) and (
                pay(C, t + 1)
                or t + 2 <= h
                and pay([s[q]], t + 2)
                and exact(tuple(C), t + 2)
            )
            if ready and solve(pos[:i] + ((p, q + 1),) + pos[i + 1 :]):
                return True
            if (
                p < q
                and exact(tuple(C + [s[p]]), t + 1)
                and solve(pos[:i] + ((p + 1, q),) + pos[i + 1 :])
            ):
                return True
        return False

    answer = solve(((0, 0),) * len(Q))
    result = [answer, len(Q), solve.cache_info().currsize]
    solve.cache_clear()
    exact.cache_clear()
    return result


def trials():
    rng = Random(5957)
    by = Counter()
    for n in range(2, 7):
        for _ in range(50):
            h = rng.randrange(2, 2 * n)
            D = tuple(
                tuple(rng.choice((-1, *range(1, h + 1))) for i in range(3))
                for j in range(n)
            )
            test, w, _ = chains(D, h)
            assert test == marker.success(D, h)
            by[n, w, test] += 1
    ordered = [(i, -1, i + 1) for i in range(3, 43)] + [
        (-1, i, i + 1) for i in range(3, 43)
    ]
    return [
        sorted((n, w, int(t), v) for (n, w, t), v in by.items()),
        chains(ordered, 80),
    ]


def run(times, inputs):
    return {
        "ranks": peaks(),
        "physical": physical(),
        "groups": [majority(m) for m in range(3, 40)],
        "profiles": trials(),
        "stocks": stocks(),
    }

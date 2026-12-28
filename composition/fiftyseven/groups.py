"""Find a shortest script with three mutually swappable final pairs."""

from collections import defaultdict
from itertools import combinations

from ..fiftysix import orderfees as old
from ..fiftythree._cut import bits


def instances():
    tests = old.past(54, "portcuts")
    starts = old.past(53, "compiler")
    for j, (prog, cap, S, P) in enumerate(old.source()):
        for no, p in enumerate(P):
            K = starts[j]["cases"][no]
            if tests[j][no]["tests"][0][0] is not None:
                continue
            ops = tests[j][no]["tests"][0][-1][1]
            X = []
            for l, a in enumerate(K["paths"]):
                v, z = old.replay(S, l, p, K["bills"][l], a, ops[l])
                assert z[-1] == 0
                X.append(list(v))
            assert all(not b & ~a for a, b in zip(*X, strict=True))
            yield (prog, cap, no - 1), S, p, K["bills"], X


def edits(S, p, X, l):
    # Require each individual change to preserve nesting.
    options = []
    for j, ((_, letters), a, b) in enumerate(zip(S, *X, strict=True)):
        if not l:
            options.append({(x, y) for x in bits(a & ~b) for y in letters if not a & y})
        else:
            options.append({(x, y) for y in bits(a & ~b) for x in bits(b)})
    for i, allowed in enumerate(options):
        prior = X[l][i - 1] if i else 0
        for j in range(i, len(S)):
            allowed = allowed & options[j]
            if not allowed:
                break
            later = X[l][j + 1] if j + 1 < len(S) else 0
            for x, y in sorted(allowed):
                cost = (bool(prior & x) + bool(later & x) - 1) * p[x] + (
                    1 - bool(prior & y) - bool(later & y)
                ) * p[y]
                yield (l, i, j, x, y), cost


def pairs(S, p, X):
    groups = defaultdict(list)
    for side in range(2):
        paths = defaultdict(list)
        for q, d in edits(S, p, X, side):
            for r in paths[q[1] - 1, d]:
                common = (q[3] == r[3]) + (q[4] == r[4])
                if common != 1:
                    continue
                f = 2 * d - p[q[3] if q[3] == r[3] else q[4]]
                if 0 < f < d:
                    groups[d, f].append((r, q))
            paths[q[2], d].append(q)
    return groups


def triple(M):
    for a, b, c in combinations(M, 3):
        q = (a, b, c)
        if any(
            not (f[1][2] < g[0][1] or g[1][2] < f[0][1]) for f, g in combinations(q, 2)
        ):
            continue
        if any(
            f[0][0] == g[0][0]
            and f[1][2] + 1 == g[0][1]
            and set(f[1][3:]) & set(g[0][3:])
            for f in q
            for g in q
        ):
            continue
        w = tuple(z for block in q for z in block)
        if not all(
            any(
                len({z[t] for z in w if z[0] == l}) == sum(z[0] == l for z in w)
                for t in (3, 4)
            )
            for l in (0, 1)
        ):
            continue
        return w
    return None


# Zero entries are slots unused on this program.
FEES = (
    0,
    4,
    6,
    4,
    4,
    7,
    7,
    1,
    7,
    7,
    6,
    1,
    0,
    7,
    7,
    0,
    7,
    4,
    0,
    3,
    5,
    5,
    1,
    7,
    1,
    7,
    1,
    1,
    2,
    1,
    0,
    1,
    1,
    6,
    1,
    7,
    0,
    1,
    5,
    7,
    7,
    0,
    1,
    7,
    7,
    7,
    1,
    6,
    5,
    5,
    7,
    1,
    0,
    7,
    5,
    4,
    0,
    1,
    0,
    1,
    7,
    5,
    7,
    0,
    1,
    1,
    1,
)
CHANGES = ((0, 11, 22, 2, 47, 5), (19, 26, 34, 33, 10, 23), (27, 30, 36, 4, 55, 61))


def sample():
    (_, S, _, _, V) = next(z for z in instances() if z[0] == (1874, 12, 0))
    x, y = V
    y0 = y.copy()
    moves = []
    for i, k, j, a, b, c in CHANGES:
        for u, w, q in [(i, k, a), (k + 1, j, b)]:
            assert not (u and y[u - 1] & (1 << q) or y[w + 1] & (1 << q))
            for r in range(u, w + 1):
                assert y0[r] & (1 << c) and not (y0[r] | x[r]) & (1 << q)
                y0[r] ^= (1 << q) | (1 << c)
            moves.append((1, u, w, 1 << q, 1 << c))
    return S, x, y0, y, moves


def check_optima(S, x, y, price, debt):
    from ..fiftythree._cut import counts, layers, preprocess, table

    bills = []
    options = []
    for l, z in enumerate([x, y]):
        optimum, G = layers(preprocess(table(S, l)), price)
        assert old.check(S, l, price, z) == optimum
        bills.append(optimum)
        options.append(counts(G))
        if not l:
            ways = {0: 1}
            for start, R in zip(z, G, strict=True):
                ways = {
                    u: sum(ways.get(v, 0) for v in prev)
                    for u, prev in R.items()
                    if not (u & ~start & ~debt)
                }
            options.append(ways[0])
    return bills, options


def alternatives(S, x, y, price, fee, h, names):
    """All shortest words, obligatorily spending each move on a fresh defect.
    The large schedule must be rigid under restricted additions before use.
    """
    from functools import cache

    bits_at = [sum(r) for k, r in S]
    spent = 0

    @cache
    def extensions(V, left):
        nonlocal spent
        spent += 1
        if not left:
            assert all(not b & ~a for a, b in zip(x, V, strict=True))
            return [((), ())] if old.check(S, 1, price, V) == fee else []
        out = []
        for r in bits(left):
            new = left ^ r
            todo = [j for j, (a, b) in enumerate(zip(x, V, strict=True)) if b & ~a & r]
            i, j = todo[0], todo[-1]
            if not all(t & r for t in V[i : j + 1]):
                continue
            u = i
            while u and V[u - 1] & r:
                u -= 1
            w = j
            while w + 1 < len(V) and V[w + 1] & r:
                w += 1
            for b in range(u, i + 1):
                mask = bits_at[b] & ~V[b]
                for t in range(b, w + 1):
                    mask &= bits_at[t] & ~V[t] & (x[t] | new)
                    if t < j:
                        continue
                    for a in bits(mask):
                        W = V[:b] + tuple(v ^ r ^ a for v in V[b : t + 1]) + V[t + 1 :]
                        if old.check(S, 1, price, W) > fee + h:
                            continue
                        for seq, letters in extensions(W, new):
                            out.append(
                                (((1, b, t, r, a),) + seq, (names[r],) + letters)
                            )
        return out

    words = extensions(tuple(y), sum(names))
    groups = defaultdict(set)
    for z, order in words:
        R = tuple(sorted(z, key=lambda k: names[k[3]]))
        assert tuple(R[i] for i in order) == z
        groups[R].add("".join(map(str, order)))
    return spent, groups


def compact(orders):
    from ..fiftysix.thirdloan import classes

    C = classes(orders)
    return [len(orders), sorted(map(len, C))]


def calendar(moves, h):
    from itertools import permutations

    words = {}
    for order in permutations(range(6)):
        m = 0
        price = [moves[0]]
        for k in order:
            m |= 1 << k
            price.append(moves[m])
        if max(price) <= h:
            words["".join(map(str, order))] = price
    return words


def schedule(S, x, y0, y, moves, fees):
    p = {1 << i: c for i, c in enumerate(fees) if c}
    assert set(p) == {a for n, V in S for a in V}
    names = {q[3]: i for i, q in enumerate(moves)}
    debt = 0
    for a, b in zip(x, y0, strict=True):
        debt |= b & ~a
    assert debt == sum(names)
    bills, options = check_optima(S, x, y, p, debt)
    assert options[1] == 1
    F = old.check(S, 1, p, y0) - bills[1]
    # The historical states() anchors the starting price to zero.
    # Here it is the endpoint that has zero excess.
    D, _ = old.states(S, p, moves, [x, y0], bills)
    D[0] = F
    (d,) = {p[c] - p[r] for l, a, b, r, c in moves}
    assert d > 0
    start = [p[c] - 2 * d for l, a, b, r, c in moves[::2]]
    for m in range(64):
        assert D[m] == sum(
            [f, f + d, f + d, 0][(m >> i) & 3]
            for i, f in zip((0, 2, 4), start, strict=True)
        )
    cases = []
    for h in range(F, F + 3 * d + 1):
        visited, g = alternatives(S, x, y0, p, bills[1], h, names)
        items = []
        for z, V in sorted(g.items()):
            stats = old.analyze(S, p, list(z), [x, y0], bills, h)
            n, components = compact(V)
            assert stats["size"] == n
            assert (
                sorted(j for j, k in stats["components"] for _ in range(k))
                == components
            )
            items.append(
                [
                    [(a, b, q.bit_length() - 1) for l, a, b, r, q in z],
                    n,
                    components,
                    stats["adjacent"],
                ]
            )
        assert g.get(tuple(moves), set()) == set(calendar(D, h))
        cases.append({"budget": h, "states": visited, "solutions": items})
    return {
        "prices": fees,
        "costs": bills,
        "allowed": options,
        "excess": F,
        "marks": [D[i] for i in range(64)],
        "outcomes": cases,
    }


def run(times, inputs):
    S, x, y0, y, moves = sample()
    trials = []
    for ident, T, p, _, X in instances():
        found = pairs(T, p, X)
        assert not any(triple(h) for h in found.values())
        trials.append(sum(map(len, found.values())))
    return {
        "original": trials,
        "runs": CHANGES,
        "start": [x, y0],
        "end": y,
        "schedules": [schedule(S, x, y0, y, moves, FEES)],
    }

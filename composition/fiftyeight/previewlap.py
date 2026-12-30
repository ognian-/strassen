"""Closed slope-two decks on all lengths from 27, including the 30-step exception."""

from collections import Counter
from itertools import product
from math import gcd, lcm

from ..fiftyseven.windowbound import graph
from ..fiftysix.twothirds import deck, jets, powers


def length(p):
    return 15 if p == 10 else 2 * p - (4, 6, 5)[p % 3]


def gaps(p):
    q, r = divmod(p, 3)
    return q - 1, q + int(r == 2), q + 1 + int(r > 0)


def masks(p):
    a, b, c = gaps(p)
    return tuple(
        tuple(sorted([i, (i + a) % p, (i - r) % p])) for i in range(p) for r in [c, b]
    )


def letters(p, markers):
    u = [int(bit) for i in range(p) for bit in ("100" if i in markers else "001")]
    return "".join(
        "DEN"[(i % 3 == 1) + x - 2 * u[(i + 1) % len(u)]] for i, x in enumerate(u)
    )


def upper_tiny(p):
    # Literal joins of the old tour, no short-piece or period simplifications.
    n = 3 * p
    L = length(p) - 1
    cases = Counter()
    for a in range(n // 2 + 1):
        for b in range(n // 2 + 1):
            P = a + b
            for c in range(a, n - P + 1):
                d = n - P - c
                if not P or c < d or d < b:
                    continue
                g = gcd(P, c - a, d - b)
                if g < 2:
                    continue
                U = list(range(n))
                for j in range(L):
                    for i, h in ((j, j + P), (j + a, j + P + c)):
                        x, y = U[i % n], U[h % n]
                        if x != y:
                            U = [x if t == y else t for t in U]
                V = sorted(set(U))
                if sum(len(set(U[i::g])) > 1 for i in range(g)) < 2:
                    continue
                new = U[:a] + U[P + c :] + U[P : P + c] + U[a:P]
                if any(new == U[k:] + U[:k] for k in range(0, n, g)):
                    continue
                cases["joins"] += 1
                for v in product(range(2), repeat=len(V)):
                    row = dict(zip(V, v, strict=True))
                    u = [row[i] for i in U]
                    # Complementing b,u simultaneously negates every digit.
                    if u[0]:
                        continue
                    for base in product(range(2), repeat=g):
                        cases["tests"] += 1
                        if sum(base) * n != sum(u) * g:
                            continue
                        if sum(j != base[i % g] for i, j in enumerate(u)) != 2 * p:
                            continue
                        if any(
                            j == base[i % g] and j != u[(i + 1) % n]
                            for i, j in enumerate(u)
                        ):
                            continue
                        cases["legal"] += 1
                        s = "".join(str(j + 2 * base[i % g]) for i, j in enumerate(u))
                        assert s[:a] + s[P + c :] + s[P : P + c] + s[a:P] in s + s
    return dict(cases)


def holes(h, t, s):
    return set(range(-h - 2 * t, -s - t)), set(range(-h - s, 0))


def shifts(h, t, s):
    I, J = holes(h, t, s)
    return sorted({i - j for i in I | {z - 3 * t for z in J} for j in I | J})


def parameters(p):
    h = 2 * p + 1 - length(p)
    for g in range(2, h - 1):
        if 3 * p % g:
            continue
        for t in range(2 * (g + 2 - h), h - g):
            P = p + t
            if not t or P % g:
                continue
            assert g in (2, 3)
            for s in range(g + 2 - h, t // 2 + 1):
                possible = shifts(h, t, s)
                for Y in range(g, p - t + s + 1, g):
                    X = P - 3 * t - Y
                    if 0 < X <= p - s and X % P and Y % P and gcd(X, Y, P) == g:
                        for y in possible:
                            if (Y - y) % P == 0:
                                yield g, t, s, Y, y
                                break
                        else:
                            if p < 180:
                                # Coincident differences could leave a shorter
                                # period. Keep it unless a full residue class
                                # cannot fit in both holes at once.
                                I, J = holes(h, t, s)
                                v = gcd(P, 3 * t)
                                both = {i % P for i in I} & {i % P for i in J}
                                if any(set(range(j, P, v)) <= both for j in range(v)):
                                    yield g, t, s, Y, Y


def summarize(p, params):
    g, t, s, Y, _y = params
    P = p + t
    X = P - 3 * t - Y
    h = 2 * p + 1 - length(p)
    c, d = p - s, p - t + s
    a = c - X
    I, J = holes(h, t, s)
    labels = graph(I, J, -X, Y, 0, P - 1, True)
    # A and B make one complete W. C starts at 0 and D at a.
    seq = [labels[i % P] for i in range(P + c)] + [
        labels[(a + i) % P] for i in range(d)
    ]
    classes = [Counter(seq[j::g]) for j in range(g)]
    varying = [i for i, row in enumerate(classes) if len(row) > 1]
    if len(varying) < 2:
        return None
    if g == 2:
        # Either phase would have to contain exactly p mismatches.
        return tuple(tuple(row.values()) for row in classes)
    # One constant phase. The other two vary together and are aligned.
    assert g == 3 and len(varying) == 2
    i = next(i for i in varying if (i + 1) % g in varying)
    pairs = {(seq[j], seq[(j + 1) % len(seq)]) for j in range(i, len(seq), g)}
    assert len(pairs) == len(classes[i]) == len(classes[(i + 1) % g]) == 2
    return (tuple(classes[i].values()),)


def check(p, params, period=0):
    row = summarize(p, params)
    if row is None:
        return "one"
    g, t, _s, Y, y = params
    if period:
        P = p + t
        later = (*params[:3], Y + period * ((Y - y) // P), y)
        adj = summarize(p + period, later)
        assert tuple(map(len, row)) == tuple(map(len, adj))
    else:
        adj = row
    for A, B in zip(row, adj, strict=True):
        # On at least one phase, no proper subset can have size p (two
        # phases) or p/2 (three phases), anywhere on the progression.
        for mask in range(1, 2 ** len(A) - 1):

            def total(v, mask=mask):
                return (g - 1) * sum(x for i, x in enumerate(v) if mask >> i & 1)

            u = total(A) - p
            inc = total(B) - p - period - u
            if u == 0 or (inc and -u % inc == 0 and -u // inc >= 0):
                break
        else:
            return f"count{g}"
    raise AssertionError((p, params, row, adj))


def classification():
    small = Counter()
    for p in range(14, 180):
        for params in parameters(p):
            small[check(p, params)] += 1
    large = Counter()
    spans = set()
    for p in range(180, 198):
        for params in parameters(p):
            _g, t, s, Y, y = params
            x = y + 3 * t
            v = gcd(x, y)
            period = lcm(v, 6)
            assert period <= 18
            if p >= 180 + period:
                continue
            P = p + t
            assert abs(x) <= 32 and abs(y) <= 32 and (Y - y) // P in (0, 1)
            h = 2 * p + 1 - length(p)
            I, J = holes(h, t, s)
            assert all(-24 <= i < 24 for i in I | J)
            if (x, y) not in spans:
                z = graph(set(), set(), x, y, -32, 32)
                assert z[0] == z[v]
                spans.add((x, y))
            # All endpoints of the three runs are near the seam. The
            # middle can gain one whole period without moving an endpoint.
            X = P - 3 * t - Y
            assert all(min(i % P, P - i % P) < 56 for i in (0, p - s, p - s - X, P))
            large[check(p, params, period)] += 1
    return {"finite": dict(small), "progressions": dict(large), "paths": sorted(spans)}


def strategy(rows, count, start=0):
    """Minimum-depth chronological suffix decision tree under a hard cap."""
    if len(rows) <= 1:
        return True
    if len(rows) > 2**count:
        return False
    for j in sorted(set().union(*rows)):
        if j < start:
            continue
        yes = tuple(row for row in rows if j in row)
        no = tuple(row for row in rows if j not in row)
        if yes and no:
            a = strategy(yes, count - 1, j + 1)
            if a:
                b = strategy(no, count - 1, j + 1)
                if b:
                    return [j, a, b]
    return False


def schedule(p):
    M = masks(p)
    a, _b, _c = gaps(p)
    assert len(set(M)) == 2 * p
    skip_step = 3 if p % 3 == 0 else 4
    skip = list(range(0, (p // skip_step) * skip_step, skip_step))
    if p == 10:
        skip = [0]
    assert len({tuple(j for j in row if j not in skip) for row in M}) == len(M)
    if p == 10:
        # Even two omitted addresses defeat full recovery.
        assert all(
            len({tuple(j for j in row if j not in (0, d)) for row in M}) < 20
            for d in range(1, 6)
        )
    # A first hit before a reveals one marker. The remaining probes
    # must all be strictly later in the same pass.
    depth = (p + 7) // 3
    for i in range(a):
        live = tuple(row for row in M if min(row) == i)
        assert len(live) == 6 and strategy(live, 3, i + 1)
    final = tuple(row for row in M if min(row) >= a)
    tree = strategy(final, depth - a, a)
    assert tree and len(final) == 2 * (p % 3 + 3)
    return {
        "omitted": skip,
        "adaptive": depth,
        "residual": final,
        "tree": tree,
    }


def compare(a, b, m):
    assert a[-1] == b[-1] and b not in a + a and powers(a) == powers(b)
    X, Y = map(jets, (a, b))
    assert deck(X, m - 1) == deck(Y, m - 1)
    changes = deck(X, m) - deck(Y, m)
    assert min(changes.values()) == 1
    assert deck(list(zip(a, X, strict=True)), m - 2) == deck(
        list(zip(b, Y, strict=True)), m - 2
    )
    assert deck(list(zip(a, X, strict=True)), m - 1) != deck(
        list(zip(b, Y, strict=True)), m - 1
    )
    return [m, sum(changes.values()), a[-1]]


def run(times, inputs):
    # The exceptional pair has two phases, one step longer than the
    # three-phase lower bound on this size.
    w = "EDNNDEEDNNDEEDNNDENNDEEDNNDEED"
    z = "EDNNDEEDNNDEEDEDNNDEEDNNDENNDE"
    # Rotate to a common last step.
    shift = next(j for j in range(30) if w[j - 1] == z[j - 1])
    w = w[shift:] + w[:shift]
    z = z[shift:] + z[:shift]
    exceptional = [w, z, compare(w, z, 15)]
    rows = []
    for p in [*range(9, 24), 30, 31, 32, 63, 64, 65]:
        a, b = (letters(p, v) for v in masks(p)[:2])
        clocks = [
            len(set(jets(a, x, y)) & set(jets(b, x, y)))
            for x, y in [(1, 1), (1, 2), (-2, 1), (-1, 2)]
        ]
        assert clocks == [1, 0, 0, 0]
        rows.append(
            {
                "p": p,
                "gaps": gaps(p),
                "deck": compare(a, b, length(p) - int(p == 10)),
                "clock_overlap": clocks,
                "installation": schedule(p),
            }
        )
    return {
        "tiny": [[p, upper_tiny(p)] for p in range(9, 14)],
        "thirty": exceptional,
        "upper": classification(),
        "lower": rows,
    }

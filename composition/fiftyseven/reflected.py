"""Zero supports of reflected digit paths, paid windings and one slip."""

from ..fiftysix.powerfibres import joins
from ..fortyseven.common import past


def moves(k, key):
    u, v = key
    r = k + v - 2 * u
    for d in (-1, 1) if r % 2 else (0,):
        yield d, (v, (r - d) // 2)


def bridge(k, u, v):
    a, b = u
    c, d = v
    if k % 2 == 0:
        yield from ([()] if (a, b) == (d, c) else [])
    elif b == d and abs(t := k + b - 2 * a - 2 * c) <= 1:
        yield (t,)


def tied(k):
    # Palindromic d. Union all zero supports separately at each terminal.
    # Retain one ternary path to a witness, preferring zeros.
    states = {(0, 0): (0, 0, ())}
    for i in range(k // 2):
        N = {}
        for q, (mask, n, path) in states.items():
            for d, t in moves(k, q):
                z = mask | ((not d) << i)
                cost, word = n + int(d == 0), path + (d,)
                if t in N:
                    a, b, c = N[t]
                    z |= a
                    cost, word = max((cost, word), (b, c))
                N[t] = (z, cost, word)
        states = N
    masks = 0
    best = None
    for key, (mask, n, path) in states.items():
        for mid in bridge(k, key, key):
            if mid == (0,):
                masks |= 1 << (k // 2)
            else:
                masks |= mask
            t = path + mid + path[::-1]
            if 0 in t:
                best = max(best or (0, ()), (n + int(mid == (0,)), t))
    return masks, best and best[1]


def many(k):
    """Unordered pairs grouped by difference masks, on short lengths only."""
    from collections import Counter

    states = {(0, 0): [(0, 0)]}
    for i in range(k // 2):
        N = {}
        for q, words in states.items():
            for d, t in moves(k, q):
                L = N.setdefault(t, [])
                for b in range(2) if not d else [int(d == 1)]:
                    L.extend((x + ((1 + d - b) << i), y + (b << i)) for x, y in words)
        states = N

    def rev(x):
        return int(f"{x:0{k}b}"[::-1], 2)

    C = Counter()
    for (a, b), A in states.items():
        others = (
            [(b, a)]
            if k % 2 == 0
            else [
                ((k + b - 2 * a - d) // 2, b)
                for d in (-1, 0, 1)
                if (k + b - d) % 2 == 0
            ]
        )
        for key in others:
            if key not in states:
                continue
            for mid in bridge(k, (a, b), key):
                choices = (
                    [(0, 0)]
                    if not mid
                    else [(0, 1), (1, 0)]
                    if not mid[0]
                    else [(int(mid[0] > 0),) * 2]
                )
                for x, y in A:
                    for m, n in choices:
                        for u, v in states[key]:
                            # x is rev(input) at the left, u at the right.
                            r = rev(x) ^ y ^ u ^ rev(v) ^ ((m ^ n) << (k // 2))
                            if r:
                                C[r] += 1
    assert all(t % 2 == 0 for t in C.values())
    return Counter({j: v // 2 for j, v in C.items()})


def cover(costs, required=1):
    """Multicover by public sites. One demand can force a site."""
    masks = []
    for a in sorted(costs, key=lambda x: (x.bit_count(), x)):
        if not any((t & a) == t for t in masks):
            masks.append(a)
    if any(u.bit_count() < required for u in masks):
        return [None, masks]
    if not masks:
        return [0, masks]
    best = 0
    for t in masks:
        best |= t
    seen = set()

    def visit(x):
        nonlocal best
        if x.bit_count() >= best.bit_count() or x in seen:
            return
        seen.add(x)
        t = next((a for a in masks if (a & x).bit_count() < required), 0)
        if not t:
            best = x
            return
        free = t & ~x
        while free:
            bit = free & -free
            free -= bit
            visit(x | bit)

    visit(0)
    return [best, masks]


def select(k, d):
    x = [0] * k
    y = [0] * k
    for j, c in enumerate(d):
        assert c == d[k - 1 - j]
        if c == 1:
            x[k - 1 - j] = y[j] = 1
        if c == 0:
            x[k - 1 - j] = int(2 * j < k - 1)
            y[j] = 1 - x[k - 1 - j]
    if x == y:
        i = d.index(0)
        y[i] ^= 1
        x[k - 1 - i] ^= 1
    assert x != y and [x[k - 1 - j] + y[j] - 1 for j in range(k)] == list(d)
    return x, y


def exact(k, word, slip=-1):
    # Integer real and i sqrt(15) coordinates of the two vector components.
    m = 4**k
    Z = [(m, 0)]
    for _ in range(k):
        a, b = Z[-1]
        Z.append(((a - 15 * b) // 4, (a + b) // 4))
    A, B, C, D = -2 * k * m, 0, 0, 0
    for i, t in enumerate(word):
        a, b = Z[i + int(i == slip)]
        c, d = Z[i + 1]
        A += 2 * (a if t else c)
        B += 2 * (b if t else d)
        C += 2 * (a - c)
        D += 2 * (b - d)
    return [A, B, C, D], [A * A + 15 * D * D + C * C + 15 * B * B, 2 * (B * C - A * D)]


def check(k, word):
    from ..fiftyfive import ulamsigns as lv

    x, y = select(k, word)
    diff = [i for i in range(k) if x[i] != y[i]]
    i = diff[0]
    readings = {}
    for s in (-1, i):
        U, a = exact(k, x, s)
        V, b = exact(k, y, s)
        assert s != -1 or (a == b and U != V and U[0] != V[0])
        readings[str(s)] = [a == b, U == V, U[0] == V[0]]
    geometry = []
    for lost in ([], [i]):
        paths = []
        for r in (x, y):
            _ids, P, v = lv.geometry([2 * t - 1 for t in r], lost)
            assert v[-1] == -4 * k and sum(v) == 0
            assert len(v) % 2 and all(
                (j % 2, (j + len(v)) % 2) in [(0, 1), (1, 0)] for j in range(len(v))
            )
            paths.append([lv.winding(P, lv.punctures(k)[t]) for t in diff])
        assert [a != b for a, b in zip(*paths, strict=True)] == [
            j not in lost for j in diff
        ]
        geometry.append(paths)
    return {
        "x": "".join(map(str, x)),
        "y": "".join(map(str, y)),
        "difference": diff,
        "slip": readings,
        "winding": geometry,
    }


def run(times, inputs):
    prev = past(56, "powerfibres")
    first = {}
    counts = {}
    pre = []
    examples = {}
    for k in range(1, 181):
        if k <= 150:
            n = int(prev[str(k)]["pairs"])
        else:
            n, n0, c, t = joins(k)
            counts[k] = [str(n), str(n0), c, t]
        if n:
            masks, path = tied(k)
            pre.append([k, masks, masks.bit_count(), (k + 1) // 2])
            if k > 150 and k % 2 not in first:
                first[k % 2] = k
                assert path
                examples[k] = check(k, path)
    assert len(first) == 2
    finite = {}
    for k in (5, 14, 19, 24, 29):
        c = many(k)
        assert sum(c.values()) == int(prev[str(k)]["pairs"])
        s, edges = cover(c)
        r, _ = cover(c, 2)
        finite[k] = [len(c), s, r, edges]
    return {
        "first": first,
        "extended": counts,
        "palindromes": pre,
        "examples": examples,
        "fixed": finite,
    }

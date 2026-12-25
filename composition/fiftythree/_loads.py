"""Peak partial sums around a physical mixed product. Width-one issue."""

from functools import cache
from itertools import product

from ..fiftyone.persistent import indices
from ..fiftytwo.path import union
from ..fiftytwo.robust import parts, three

MASK = (768, 49, 3123)
INC = tuple(union(MASK[i] for i in indices(p)) for p in range(8))


def packed(z, n):
    return sum(
        1 << (12 * (j % (4 * n) // 4) + 4 * (j // (4 * n)) + j % 4) for j in indices(z)
    )


def physical(sides, E, policy=2):
    n = len(sides)
    local = [[] for _ in sides]
    mixed = {}
    for _, terms in parts(sides, E):
        for _, _, z in three(n, terms)[policy][0]:
            m = packed(z, n)
            i = ((m & -m).bit_length() - 1) // 12
            j = (m.bit_length() - 1) // 12
            if i == j:
                local[i].append(m >> (12 * i))
            else:
                assert (i, j) not in mixed
                mixed[i, j] = m
    for i, j, c in E:
        assert mixed[i, j] == (MASK[c] << (12 * i)) | (MASK[c] << (12 * j))
    return [tuple(sorted(t)) for t in local]


def skyline(rows):
    # Keep one witness per componentwise minimal feature tuple.
    out = {}
    for key in sorted(rows):
        if not any(all(a <= b for a, b in zip(u, key, strict=True)) for u in out):
            out[key] = rows[key]
    return out


@cache
def table(A):
    left = tuple(union(t for t in A if t & ~x) for x in range(4096))

    def stop(x, p):
        return (x & (left[x] | INC[7 - p])).bit_count()

    def immediate(x, y, q):
        return (y & (left[x] | INC[7 - q])).bit_count()

    def drain(x, y):
        return tuple(t for t in A if t & ~x and not t & ~y)

    anchor = []
    size = []
    for p in range(8):
        v, a = min((stop(x, p), -x) for x in range(4096) if INC[p] & ~x == 0)
        anchor.append(-a)
        size.append(v)

    upper = {}
    lower = {}
    for p, c in product(range(8), range(3)):
        if p >> c & 1:
            continue
        q = p | (1 << c)
        a, b = anchor[p], anchor[q]
        assert a & ~b == 0

        # Minimum peak between saturated local prefixes. Every newly
        # contained product can be drained without introducing any bit.
        def step(x, p=p, b=b):
            for t in sorted(set(A)):
                if t & ~x and not t & ~b:
                    y = x | t
                    L = list(drain(x, y))
                    L.remove(t)
                    # The occurrence just issued no longer counts as future.
                    # All other newly contained masks still await the drain.
                    rest = [u for u in A if u & ~x]
                    rest.remove(t)
                    yield y, (y & (union(rest) | INC[7 - p])).bit_count(), (t, *L)

        pre = {a: (size[p], ())}
        for x in range(a, b + 1):
            if x not in pre:
                continue
            h, u = pre[x]
            for y, w, t in step(x):
                pair = max(h, w), u + t
                if y not in pre or pre[y] > pair:
                    pre[y] = pair

        @cache
        def post(x, b=b, q=q, step=step):
            if x == b:
                return size[q], ()
            candidates = []
            for y, w, t in step(x, q):
                j, v = post(y)
                candidates.append((max(j, w, stop(x, q)), t + v))
            return min(candidates) if candidates else (99, ())

        lo = {}
        hi = {}
        for x in range(4096):
            if INC[p] & ~x:
                continue
            y = x | MASK[c]
            i = stop(x, p)
            j = immediate(x, y, q)
            lo[i, j] = x
            if x not in pre:
                continue
            r, u = pre[x]
            h, v = post(y)
            if h < 99:
                hi[i, j, r, max(j, h)] = (u, drain(x, y) + v)
        lower[p, c] = skyline(lo)
        upper[p, c] = skyline(hi)
        assert upper[p, c]
    return tuple(size), tuple(anchor), lower, upper


@cache
def transition(A, B, p, t, c, real):
    # Each endpoint may run a prelude and an epilogue, in either order.
    # A missing second endpoint serves as a one-sided re-evaluation.
    f = table(A)
    g = table(B) if B else None
    h = 3 if real else 2
    r = f[h][p, c]
    s = g[h][t, c] if B else {((0, 0, 0, 0) if real else (0, 0)): ((), ())}
    rows = {}
    q = p | 1 << c
    u = t | 1 << c
    for a, b in product(r, s):
        i = a[0] + b[0]
        j = a[1] + b[1]
        if not real:
            rows[i, j, max(i, j)] = ()
            continue
        v, after = f[0][p], f[0][q]
        w, last = (g[0][t], g[0][u]) if B else (0, 0)
        P, D = min((max(a[2] + w, b[2] + a[0]), 0), (max(b[2] + v, a[2] + b[0]), 1))
        Q, F = min(
            (max(a[3] + b[1], b[3] + after), 0), (max(b[3] + a[1], a[3] + last), 1)
        )
        rows[i, j, max(i, j, P, Q)] = [a, b, D, F]
    return skyline(rows)


def expand(w, A, B, p, t, c, i, j):
    a, b, d, f = w
    left = table(A)[3][p, c][a]
    right = table(B)[3][t, c][b] if B else ((), ())
    before = [
        tuple(z << (12 * i) for z in left[0]),
        tuple(z << (12 * j) for z in right[0]),
    ]
    after = [
        tuple(z << (12 * i) for z in left[1]),
        tuple(z << (12 * j) for z in right[1]),
    ]
    z = (MASK[c] << (12 * i)) | ((MASK[c] << (12 * j)) if B else 0)
    return before[d] + before[1 - d], z, after[f] + after[1 - f]

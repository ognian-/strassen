"""Literal payment masks for arbitrary pairs of windows in 43--73."""

from collections import Counter
from functools import cache
from itertools import combinations

from ._tworange import JOBS, contains


def atoms(R):
    for l in range(43, 74):
        for h in range(l + 1, 74):
            for r in range(1, min(R, h - l) + 1):
                yield l, h, r


def populations(requirements, R):
    # For every permitted window record which first and second pieces it covers.
    # An empty piece is satisfied even by an empty window.
    def key(w):
        a, b = (
            bytearray((len(requirements) + 7) // 8),
            bytearray((len(requirements) + 7) // 8),
        )
        for t, g in enumerate(requirements):
            for j, X in enumerate((a, b)):
                if len(g) <= j or (w and contains((w,), (g[j],))):
                    X[t // 8] |= 1 << (t % 8)
        return int.from_bytes(a, "little"), int.from_bytes(b, "little")

    E = key(None)
    keys = [(w, *key(w)) for w in atoms(R)]
    counts = Counter()
    sample = {}

    def add(m, q):
        counts[m] += 1
        sample.setdefault(m, q)

    add(E[0] & E[1], ())
    for v, a, b in keys:
        add(a & b, (v,))
        for w, x, y in keys:
            if w[0] > v[1]:
                add((a | x) & (b | y), (v, w))
    return counts, sample


def expand(m):
    while m:
        x = m & -m
        m ^= x
        yield x.bit_length() - 1


def price(key, c):
    _s, e, d, B, L, G = key
    f, g = 1 - B, 1 - G
    distinct = L
    assert e != 15 or d >= 2
    saved = 2 * (d > 0) + f * (not d or distinct) + g * (d == 0)
    return 16 * (2 * d + f + g - int(e == 15)) - (c - 1) * saved


@cache
def denied(key):
    s, e, d, B, _, G = key
    f = ((1 - B) << 3) | ((1 - G) << (2 * s - 1))
    return tuple(
        f | (sum(3 << (2 * j) for j in c) & 0x7FFFFFFF)
        for c in combinations(range(s, e + 1), d)
    )


def deploy(key, pos):
    """Test the latest, hence hardest, deadlines in the central tie."""
    s, e, D, B, _, G = key
    y = [pos[j] for j in JOBS]
    t = [max(y[: i + 1]) for i in range(16)]
    missing = range(s, s + D)
    if len(set(t[s : e + 1])) > 1:
        return False
    for a in sorted(set(t)):
        J = [j for j in range(len(t)) if t[j] == a]
        req = [
            (
                -1
                if j in missing
                else t[j + 1]
                if j < 15 and (j != 1 or B) and (j != s - 1 or G)
                else a
            )
            - 8
            for j in J
        ]
        if any(v < z for v, z in zip(sorted(y[j] for j in J), sorted(req))):
            return False
    return True


def minimal(obligations):
    small = []
    for d in sorted(set(obligations), key=lambda x: (x.bit_count(), x)):
        if not any(z & d == z for z in small):
            small.append(d)
    return tuple(small)


def pack(q):
    """Compress identical tests. Bits 3 through 9 are separate."""
    return ((q >> 3) & 127) | sum(
        1 << (j + 2) for j in range(5, 16) if (q >> (2 * j)) & 3
    )


def unpack(q):
    return ((q & 127) << 3) | sum(
        (3 if j < 15 else 1) << (2 * j) for j in range(5, 16) if q >> (j + 2) & 1
    )


class Table:
    def __init__(self):
        # Bit q of a large integer represents requesting compressed set q.
        T = (1 << (1 << 18)) - 1
        self.T = T
        self.X = [T // ((1 << (1 << j)) + 1) << (1 << j) for j in range(18)]
        self.hit = [None, None] + [
            self.X[2 * j - 3] | self.X[2 * j - 2] if j < 5 else self.X[j + 2]
            for j in range(2, 16)
        ]
        self.mark = self.X[0]
        self.cross = [None, None] + [self.X[2 * j - 4] for j in range(2, 6)]
        self.cardinality = cache(self._cardinality)
        self.bits = cache(self._bits)
        self.weights = tuple(
            self.cardinality(5, 14, d) ^ self.cardinality(5, 14, d + 1)
            for d in range(11)
        )

    def _cardinality(self, s, e, d):
        """At least d wholly undemanded slots in s..e."""
        if d <= 0:
            return self.T
        if d > e - s + 1:
            return 0
        return self.cardinality(s + 1, e, d) | (
            self.cardinality(s + 1, e, d - 1) & ~self.hit[s]
        )

    def _bits(self, key):
        s, e, d, B, _, G = key
        x = self.cardinality(s, e, d)
        if not B:
            x &= ~self.mark
        if not G:
            x &= ~self.cross[s]
        return x

    def price_count(self, feasible):
        return 8 * sum(
            3 ** (10 - k) * (feasible & N).bit_count()
            for k, N in enumerate(self.weights)
        )

    def extremal(self, feasible):
        low = self.T ^ feasible
        high = feasible
        for i, m in enumerate(self.X):
            low &= (feasible << (1 << i)) | ~m
            high &= ((self.T ^ feasible) >> (1 << i)) | m
        return indices(low), indices(high)


def indices(T):
    data = T.to_bytes(1 << 15, "little")
    return [8 * j + h for j, v in enumerate(data) if v for h in expand(v)]


def combine(table, K):
    S = 0
    for k in K:
        S |= table.bits(k)
        if S == table.T:
            break
    return S


def catalog(book):
    return [
        (tuple(k), tuple(map(tuple, w)), p, tuple(map(tuple, mv)))
        for k, w, p, mv in book["clauses"]
    ]


def read(catalog, valid, scope, wanted):
    """Given actual labeled payment requirements, return a signed layout and a tie order."""
    from ..fiftythree._expiry import PAY, actual
    from ._tworange import positions

    wanted = set(wanted)
    assert wanted.issubset(PAY)
    requested = sum(1 << (i + j) for i, j in wanted)
    for n in valid:
        k, w, _p, moves = catalog[n]
        if not contains(scope, w):
            continue
        if not any(requested & q == 0 for q in denied(k)):
            continue
        v = actual(positions(moves))
        order = serve(v, requested)
        return n, v, order
    return None


def serve(v, requested):
    deadlines = [-1] * 16
    for bit in expand(requested):
        deadlines[bit // 2] = max(deadlines[bit // 2], v[(bit + 1) // 2][0] - 9)
    order = [-1] * 16
    for date in sorted({t for t, x in v}):
        rows = [j for j, (t, x) in enumerate(v) if t == date]
        for j, h in zip(
            sorted(rows, key=deadlines.__getitem__),
            sorted(rows, key=lambda h: abs(v[h][1])),
            strict=True,
        ):
            assert abs(v[h][1]) - 17 >= deadlines[j]
            order[j] = h
    return order


def pack_words(values, width):
    import zlib
    from base64 import b64encode

    raw = b"".join(v.to_bytes(width, "little") for v in values)
    return b64encode(zlib.compress(raw, 9)).decode()


def unpack_words(text, width):
    import zlib
    from base64 import b64decode

    raw = zlib.decompress(b64decode(text))
    assert not len(raw) % width
    return [
        int.from_bytes(raw[i : i + width], "little") for i in range(0, len(raw), width)
    ]


def deletes(low, high):
    choices = [sum(1 << j for j, q in enumerate(high) if q >> i & 1) for i in range(18)]
    universe = (1 << len(high)) - 1
    for m in low:
        for i in expand(m):
            good = universe
            for j in expand(m ^ 1 << i):
                good &= choices[j]
            assert good and not good & choices[i]
            k = (good & -good).bit_length() - 1
            assert m & ~high[k] == 1 << i
            yield k


def decoder(row):
    successes = unpack_words(row["accept"], 3)
    failures = unpack_words(row["conflicts"], 3)
    removal = iter(unpack_words(row["deletions"], 2))
    for f in failures:
        for i in expand(f):
            v = successes[next(removal)]
            assert f & ~v == 1 << i
            yield f, i, v
    assert next(removal, None) is None


def recover(row, table):
    """Union of downsets. Useful when checking data reconstructed from maximal masks."""
    from functools import reduce
    from operator import or_

    return reduce(
        or_, (satisfying(q, table) for q in unpack_words(row["accept"], 3)), 0
    )


def satisfying(q, table):
    z = table.T
    for i in expand(((1 << 18) - 1) ^ q):
        z &= ~table.X[i]
    return z

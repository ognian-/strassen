"""Frozen file grammar and reader for the finite forward dictionary."""

from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import pairwise
from math import comb

from ..liv_pilot.bytebook import P
from ._compass import book, suffix_observe
from ._fieldprice import code, direct, huffman

NAMES = (
    "M1",
    "M2",
    "M2rank",
    "M2joint",
    "M3",
    "M3huff",
    "M4",
    "M5",
    "M5hex",
    "M5tri",
    "M5local",
    "M5perm",
    "M5simplex",
    "M5grid",
    "Learned",
)
KFIELD = ("", "0", "10", "11")
STRIDES = (0, 64, 256)
WIDTH = (1, 2, 4)
MIXED = ("11", "10", "0")
SIZES = (0, 32, 528, 5984)


def bits(x, n):
    if not 0 <= x < (1 << n):
        raise ValueError((x, n))
    return f"{x:0{n}b}" if n else ""


def aligned(s):
    if not s:
        return b""
    return int(s.ljust((len(s) + 7) // 8 * 8, "0"), 2).to_bytes((len(s) + 7) // 8)


def gamma(z):
    return "0" * (z.bit_length() - 1) + format(z, "b")


def correction(e, table, d):
    z = 2 * d + 1 if d >= 0 else -2 * d
    if e == 0:
        return gamma(z)
    if e == 1:
        return "0" if d == 0 else "1" + gamma(2 * d - 1 if d > 0 else -2 * d)
    if d in table:
        return table[d]
    return table[None] + gamma(z)


def colex(t):
    return sum(comb(i + j - 2, j) for j, i in enumerate(t, 1))


def joint(t):
    return sum(SIZES[: len(t)]) + colex(t)


@cache
def values(row, learned=()):
    if row == 15:
        if (
            len(set(learned)) != 32
            or len(learned) != 32
            or any(not 0 <= i < len(book()) for i in learned)
        ):
            raise ValueError("invalid learned ranks")
        return tuple(book()[i][0] for i in learned)
    if learned or row not in range(1, 15):
        raise ValueError("invalid row")
    if row == 12:
        return values(1)[::-1]
    if row == 13:
        return tuple(1 + joint(t) for _, t in book())
    if row == 14:
        return tuple(1 + 10 * i for i in range(len(book())))
    if row != 1:
        return values(1)
    return tuple(v for v, _ in book())


def addresses(row):
    """Emit (bits, length of tuple-size field, length of observation field)."""
    if row == 15:
        for i in range(32):
            yield bits(i, 5), 0, 0
        return
    if row == 6:
        gaps = huffman(Counter(j - i for _, t in book() for i, j in pairwise(t)))
    if 7 <= row <= 11:
        kind = {9: "hex", 10: "triangle"}.get(row, "square")
        op = 3 if row == 11 else 1
        groups = [defaultdict(list) for _ in range(4)]
        for _, t in book():
            groups[len(t)][suffix_observe(kind, (), t, op)].append(t)
        obs, rest = {}, {}
        for group in groups[1:]:
            words = huffman({a: len(L) for a, L in group.items()})
            for a, L in group.items():
                for j, t in enumerate(sorted(L)):
                    obs[t] = bits(*words[a])
                    supplement = direct(kind, op, 1, t) if row == 7 else code(j, len(L))
                    rest[t] = bits(*supplement)
    for _, t in book():
        k = len(t)
        leader = KFIELD[k] if row != 4 else ""
        o = ""
        if row == 1:
            tail = "".join(bits(P[i - 1], 8) for i in t)
        elif row == 2:
            tail = "".join(bits(i - 1, 5) for i in t)
        elif row == 3:
            tail = bits(*code(colex(t), SIZES[k]))
        elif row == 4:
            tail = bits(*code(joint(t), len(book())))
        elif row in (5, 6):
            tail = bits(t[0] - 1, 5) + "".join(
                gamma(j - i + 1) if row == 5 else bits(*gaps[j - i])
                for i, j in pairwise(t)
            )
        else:
            o = obs[t]
            tail = rest[t]
        yield leader + o + tail, len(leader), len(o)


@cache
def codes(row):
    if row not in range(1, 16):
        raise ValueError("missing row")
    if 12 <= row <= 14:
        return codes(8)
    words = tuple(addresses(row))
    if any(b.startswith(a) for a, b in pairwise(sorted(w[0] for w in words))):
        raise ValueError("ambiguous address")
    return words


@cache
def index(row):
    if 12 <= row <= 14:
        return index(8)
    d = {s: j for j, (s, _, _) in enumerate(codes(row))}
    return d, tuple(sorted({len(s) for s in d}))


def nearest(x, V):
    j = bisect_left(V, x)
    if j and (j == len(V) or x - V[j - 1] <= V[j] - x):
        return V[j - 1]
    return V[j]


def training(data):
    return Counter(
        int.from_bytes(data[i : i + w])
        for w in WIDTH
        for i in range(0, len(data) - w + 1, w)
    )


@dataclass(frozen=True)
class Fit:
    learned: tuple
    named: tuple
    depths: tuple


@cache
def fit(freq, row):
    if 1 < row <= 12:
        return fit(freq, 1)
    learned = ()
    if row == 15:
        V = values(1)
        uses = Counter()
        for x, n in freq:
            uses[nearest(x, V)] += n
        learned = tuple(sorted(range(len(V)), key=lambda i: (-uses[V[i]], i))[:32])
    V = sorted(values(row, learned))
    err = Counter()
    for x, n in freq:
        err[x - nearest(x, V)] += n
    named = tuple(
        sorted(
            (d for d in err if -32768 <= d < 32768), key=lambda d: (-err[d], abs(d), d)
        )[:32]
    )
    weights = {i: err[d] + 1 for i, d in enumerate(named)}
    weights[len(named)] = err.total() - sum(err[d] for d in named) + 1
    h = huffman(weights)
    return Fit(learned, named, tuple(h[i][1] for i in weights))


def descriptor(model, e):
    fields = "".join(bits(i, 13) for i in model.learned)
    if e == 2:
        fields += bits(len(model.named), 6)
        fields += "".join(bits(d & 65535, 16) for d in model.named)
        fields += "".join(bits(d, 6) for d in model.depths)
    return fields


def canonical(named, depths):
    if (
        len(set(named)) != len(named)
        or len(named) > 32
        or len(depths) != len(named) + 1
        or max(depths) > len(named)
    ):
        raise ValueError("bad error alphabet")
    words = {}
    v = k = 0
    for j in sorted(range(len(depths)), key=depths.__getitem__):
        b = depths[j]
        v <<= b - k
        words[named[j] if j < len(named) else None] = bits(v, b)
        k = b
        v += 1
    if v != 1 << k:
        raise ValueError("incomplete code")
    return words


class Cursor:
    def __init__(self, data):
        n = 8 * len(data)
        self.s = bits(int.from_bytes(data), n)
        self.p = 0

    def get(self, n):
        p = self.p
        self.p += n
        if self.p > len(self.s):
            raise ValueError("short field")
        return int(self.s[p : self.p], 2) if n else 0

    def symbol(self, words, lengths):
        for n in lengths:
            s = self.s[self.p : self.p + n]
            if s in words and len(s) == n:
                self.p += n
                return words[s]
        raise ValueError("unknown prefix")

    def ordinary(self, flag):
        j = self.s.find("1", self.p)
        if j < 0 or j - self.p > 32:
            raise ValueError("correction too long")
        z = self.get(2 * (j - self.p) + 1)
        return (z // 2 + flag) if z % 2 else -(z // 2)

    def end(self):
        if self.get((-self.p) % 8) or self.p != len(self.s):
            raise ValueError("surplus or nonzero padding")


class Reader:
    """No training data, source, solver or encoder witnesses at decode time."""

    def __init__(self, data):
        if len(data) < 6:
            raise ValueError("short header")
        self.n = int.from_bytes(data[:4])
        row, mode = data[4:6]
        if not 1 <= row <= 15 or mode >= 36:
            raise ValueError("bad selector")
        self.stride = STRIDES[mode // 12]
        self.e = mode // 4 % 3
        self.width = mode % 4
        start = 6
        learned = ()
        if row == 15:
            r = Cursor(data[start : start + 52])
            learned = tuple(r.get(13) for _ in range(32))
            start += 52
        self.V = values(row, learned)
        self.words = index(row)
        if self.e == 2:
            if len(data) <= start or data[start] >> 2 > 32:
                raise ValueError("bad named count")
            m = data[start] >> 2
            size = (12 + 22 * m + 7) // 8
            r = Cursor(data[start : start + size])
            r.get(6)
            named = tuple((r.get(16) ^ 32768) - 32768 for _ in range(m))
            table = canonical(named, tuple(r.get(6) for _ in range(m + 1)))
            r.end()
            self.errors = (
                {s: d for d, s in table.items()},
                tuple(sorted(set(map(len, table.values())))),
            )
            self.named = set(named)
            start += size
        self.block = self.stride or max(self.n, 1)
        self.chunks = (self.n + self.block - 1) // self.block
        end = start + 4 * max(0, self.chunks - 1)
        if end > len(data) or (not self.chunks and end != len(data)):
            raise ValueError("bad directory size")
        self.body = memoryview(data)[end:]
        self.cuts = (
            0,
            *(int.from_bytes(data[i : i + 4]) for i in range(start, end, 4)),
            len(self.body),
        )
        if self.chunks and any(j <= i for i, j in pairwise(self.cuts)):
            raise ValueError("bad directory offsets")

    def read_error(self, r):
        if self.e == 2:
            d = r.symbol(*self.errors)
            if d is not None:
                return d
            d = r.ordinary(False)
            if d in self.named:
                raise ValueError("escaped named correction")
            return d
        if self.e == 1 and not r.get(1):
            return 0
        return r.ordinary(self.e == 1)

    def chunk(self, i):
        if not 0 <= i < self.chunks:
            raise IndexError(i)
        r = Cursor(self.body[self.cuts[i] : self.cuts[i + 1]])
        n = min(self.block, self.n - self.block * i)
        out = bytearray()
        while len(out) < n:
            if self.width == 3:
                w = 4 if not r.get(1) else 1 if r.get(1) else 2
                if len(out) + w > n:
                    raise ValueError("record crosses restart")
            else:
                w = WIDTH[self.width]
                if len(out) + w > n:
                    out.extend(r.get(8) for _ in range(n - len(out)))
                    break
            if r.get(1):
                x = self.V[r.symbol(*self.words)] + self.read_error(r)
                if not 0 <= x < 1 << (8 * w):
                    raise ValueError("out of range")
            else:
                x = r.get(8 * w)
            out.extend(x.to_bytes(w))
        r.end()
        return bytes(out)

    def decode(self):
        return b"".join(self.chunk(i) for i in range(self.chunks))

    def access(self, k):
        if not 0 <= k < self.n:
            raise IndexError(k)
        i, j = divmod(k, self.block)
        return self.chunk(i)[j]

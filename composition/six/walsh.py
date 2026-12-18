"""Compile, cost and certify exact unnormalized Sylvester transforms."""

from collections import Counter
from itertools import permutations, product
from time import perf_counter

from ..cancellation import orient
from .overlap import solve
from .steiner import normalize, search


class Program:
    """Signed one-based references. Each instruction adds or scales by 2**k."""

    def __init__(self, n):
        self.n = n
        self.ops = []
        self.memo = {}

    def add(self, i, j):
        self.ops.append((i, j, 0))
        return self.n + len(self.ops)

    def scale(self, i, k):
        if not k:
            return i
        if i < 0:
            return -self.scale(-i, k)
        if (i, k) not in self.memo:
            self.ops.append((i, 0, k))
            self.memo[i, k] = self.n + len(self.ops)
        return self.memo[i, k]

    def execute(self, x):
        """Fixed point evaluation. The caller supplies enough denominator bits."""
        if len(x) != self.n:
            raise ValueError("wrong input size")
        data = [0, *x]

        def read(i):
            return data[i] if i > 0 else -data[-i]

        for i, j, k in self.ops:
            if k < 0:
                v, r = divmod(read(i), 1 << -k)
                if r:
                    raise ArithmeticError("insufficient precision")
            elif k:
                v = read(i) << k
            else:
                v = read(i) + read(j)
            data.append(v)
        return [read(i) for i in self.outputs]

    def check(self):
        n = self.n
        scale = 1 << n.bit_length()
        growth = scale
        for j in range(n):
            x = [0] * n
            x[j] = scale
            # Inline the interpreter to also observe every intermediate coefficient.
            data = [0, *x]
            for i, h, k in self.ops:
                a = data[i] if i > 0 else -data[-i]
                if not k:
                    a += data[h] if h > 0 else -data[-h]
                elif k > 0:
                    a <<= k
                else:
                    a, r = divmod(a, 1 << -k)
                    if r:
                        raise ArithmeticError("inexact coefficient")
                data.append(a)
            growth = max(growth, max(data), -min(data))
            y = [data[i] if i > 0 else -data[-i] for i in self.outputs]
            if y != [(-scale if (i & j).bit_count() % 2 else scale) for i in range(n)]:
                raise ArithmeticError(("wrong column", j))
        sample = [scale * (i * i - 3 * i + 7) for i in range(n)]
        if self.execute(self.execute(sample)) != [n * x for x in sample]:
            raise ArithmeticError("failed involution")
        return growth / scale

    def ledger(self):
        counts = Counter(abs(i) for a, b, k in self.ops for i in (a, b) if i)
        counts.update(map(abs, self.outputs))
        initial = counts.copy()
        live = peak = self.n
        depth = [0] * (self.n + 1)
        scales = {}
        fused = 0
        for index, (a, b, k) in enumerate(self.ops, self.n + 1):
            depth.append(max(depth[abs(a)], depth[abs(b)]) + 1)
            if not counts[index]:
                raise ArithmeticError("dead operation")
            if k:
                scales[index] = k
            elif any(i in scales and initial[i] == 1 for i in (abs(a), abs(b))):
                fused += 1
            for i in (abs(a), abs(b)):
                if i:
                    counts[i] -= 1
                    if not counts[i]:
                        live -= 1
            live += 1
            peak = max(peak, live)
        adds = len(self.ops) - len(scales)
        return dict(
            adds=adds,
            scalings=Counter(scales.values()),
            charged=len(self.ops),
            add_only=None if any(k < 0 for k in scales.values()) else adds + sum(scales.values()),
            with_fma=len(self.ops) - fused,
            depth=max(depth),
            live=peak,
            reads=adds + len(self.ops),
            writes=len(self.ops),
        )


def steiner(p, x, integer=False):
    n = len(x)
    data = search(n)["best"]
    z = data["center"]
    leaves = data["order"]
    sums = {1 << i: (-x[j] if z >> i & 1 else x[j]) for i, j in enumerate(leaves)}
    size = 1
    while size < n:
        for i in range(0, n, 2 * size):
            s = ((1 << size) - 1) << i
            sums[s | (s << size)] = p.add(sums[s], sums[s << size])
        size *= 2
    forms = {0: p.scale(sums[(1 << n) - 1], 0 if integer else -1)}
    for parent, child, s in data["moves"]:
        if parent & s not in (0, s):
            raise ArithmeticError("nonuniform patch")
        v = p.scale(sums[s], int(integer))
        y = p.add(forms[parent], v if parent & s else -v)
        forms[child] = y if parent ^ s == child else -y
    out = []
    for i in range(n):
        mask = z ^ sum(((i & j).bit_count() % 2) << k for k, j in enumerate(leaves))
        y = forms[normalize(n, mask)]
        out.append(y if normalize(n, mask) == mask else -y)
    return out


def ar(p, x):
    """Alman–Rao combination with inputs 1..7 preweighted by two."""
    a, b, c, d, e, f, g, h = x
    plus = p.add
    bc, dh, fg = plus(b, c), plus(d, h), plus(f, g)
    total = p.scale(plus(plus(bc, dh), plus(fg, e)), -1)
    diff = plus(a, -total)
    u, v, w = [plus(diff, i) for i in (d, e, h)]
    return [
        plus(a, total),
        plus(v, plus(c, g)),
        plus(v, plus(b, f)),
        plus(v, dh),
        plus(u, bc),
        plus(w, plus(c, f)),
        plus(w, plus(b, g)),
        plus(u, fg),
    ]


def sussman(p, x):
    """Independent encoding of the published 8-point half transform."""
    a, b, c, d, e, f, g, h = x
    plus = p.add
    ah, bg, cf, de = plus(a, h), plus(b, g), plus(c, -f), plus(d, -e)
    u, v = plus(ah, -bg), plus(cf, de)
    centre = p.scale(plus(u, -v), -1)
    r, t = plus(centre, -h), plus(centre, -f)
    q, j = plus(r, g), plus(t, -e)
    y2, y3 = plus(r, b), plus(t, d)
    return [plus(ah, -j), plus(q, cf), y2, y3, plus(y2, v), plus(u, -y3), plus(j, bg), plus(q, de)]


def build(blocks, order=None):
    """Each tag contains a method and a count of physical bit positions."""
    d = sum(k for method, k in blocks)
    order = tuple(range(d)) if order is None else order
    if sorted(order) != list(range(d)):
        raise ValueError("axis permutation")
    n = 1 << d
    p = Program(n)
    layers = []
    offset = 0
    halves = 0
    weights = [0] * n
    for method, k in blocks:
        bits = [1 << i for i in order[offset : offset + k]]
        offset += k
        mask = sum(bits)
        if method == "ar":
            for j in range(n):
                weights[j] += bool(j & mask)
        if method in ("half", "sussman"):
            halves += 1
        layers.append(
            (
                method,
                mask,
                [sum(b for i, b in enumerate(bits) if j >> i & 1) for j in range(1 << k)],
            )
        )
    refs = [p.scale(i + 1, k) for i, k in enumerate(weights)]
    for method, mask, steps in layers:
        for start in range(n):
            if start & mask:
                continue
            x = [refs[start + j] for j in steps]
            if method == "butterfly":
                a, b = x
                y = [p.add(a, b), p.add(a, -b)]
            elif method == "ar":
                y = ar(p, x)
            elif method == "sussman":
                y = sussman(p, x)
            elif method in ("half", "integer"):
                y = steiner(p, x, method == "integer")
            else:
                raise ValueError(method)
            for i, r in zip(steps, y, strict=True):
                refs[start + i] = r
    p.outputs = [p.scale(i, halves) for i in refs]
    return p


def tilings(d):
    if not d:
        yield ()
    for k in range(1, min(d, 3) + 1):
        for name in ("butterfly",) if k == 1 else ("integer", "half"):
            for t in tilings(d - k):
                yield ((name, k),) + t


def layouts(d):
    counts = Counter()
    for blocks in tilings(d):
        for order in permutations(range(d)):
            p = build(blocks, order)
            p.check()
            row = p.ledger()
            counts[row["adds"], row["charged"], row["with_fma"], row["depth"], row["live"]] += 1
    return [
        dict(adds=a, charged=c, with_fma=f, depth=d, live=peak, count=count)
        for (a, c, f, d, peak), count in sorted(counts.items())
    ]


def family(d, scaled):
    """Sussman's second construction. Store only half the Walsh rows below the root.

    At each nonroot level, even blocks keep their lower frequencies and odd
    blocks their upper frequencies. Two levels down the required quarter
    forms are therefore already available. See the linked recurrence in the report.
    """
    if d < 2:
        raise ValueError("need at least four points")
    n = 1 << d
    p = Program(n)
    layers = [{(i, 0): i + 1 for i in range(n)}]
    layers.append(
        {(i, (i >> 1) & 1): p.add(i + 1, (-1 if i & 2 else 1) * (i + 2)) for i in range(0, n, 2)}
    )
    for level in range(2, d + 1):
        m = 1 << level
        q = m // 4
        top = m == n
        outputs = {}
        shift = int(scaled and level % 2 == 0)
        for start in range(0, n, m):
            for j in range(q):
                right = int(2 * j >= q)
                s = (2 * right - 1) if top else (-1 if start & m else 1)
                a = layers[-1][start, j]
                b = layers[-1][start + 2 * q, j + q]
                sign = 2 * right - 1
                centre = p.scale(p.add(a, s * sign * b), -shift)

                def corner(i):
                    return p.scale(layers[-2][start + (2 * i + right) * q, j], int(not scaled))

                low = p.add(centre, s * corner(1))
                high = p.add(sign * centre, -sign * corner(0))
                off = (1 - s) * q
                outputs[start, j + off] = low
                outputs[start, j + q + off] = high
                if top:
                    other = 2 * q - off
                    outputs[start, j + other] = p.add(p.scale(a, 1 - shift), -low)
                    outputs[start, j + q + other] = p.add(high, -s * p.scale(b, 1 - shift))
        layers.append(outputs)
    p.outputs = [p.scale(layers[-1][0, j], d // 2 if scaled else 0) for j in range(n)]
    return p


def run(times):
    table = {}
    for d in (2, 3, 4, 6, 9):
        n = 1 << d
        table[n] = {}
        times[n] = {}
        base = (("butterfly", 1),)
        for name in (
            "butterfly",
            "ar",
            "sussman",
            "half",
            "integer",
            "family_fma",
            "family_scaled",
        ):
            if name == "butterfly":
                blocks = base * d
            elif d == 2:
                if name in ("ar", "sussman"):
                    continue
                blocks = ((name, d),)
            else:
                blocks = base * (d % 3) + ((name, 3),) * (d // 3)
            p = family(d, name == "family_scaled") if name.startswith("family_") else build(blocks)
            table[n][name] = dict(p.ledger(), max_coefficient=p.check())
            x = [n * (j - 3) for j in range(n)]
            runs = 1 + 16384 // len(p.ops)
            start = perf_counter()
            for _ in range(runs):
                p.execute(x)
            times[n][name] = (perf_counter() - start) / runs
    rows = tuple(tuple((-1) ** ((i & j).bit_count()) for i in range(4)) for j in range(4))
    alphabet = {orient(v) for v in product((-1, 0, 1), repeat=4) if any(v)}
    return dict(
        ternary_four=solve(rows, extra=alphabet),
        search={n: search(n) for n in (4, 8)},
        layouts={1 << d: layouts(d) for d in (2, 3, 4)},
        benchmarks=table,
    )

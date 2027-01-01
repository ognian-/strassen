"""Flow sections of the nonplanar cubic graph and certificates for their isolation."""

from collections import Counter
from itertools import product

from ._write import emit


def array(d, x, w=1):
    b, c, h = x
    return tuple(
        v % d for v in [w, b, -w - b, c, h, -c - h, -w - c, -b - h, w + b + c + h]
    )


def points(d):
    return [x for x in product(range(1, d), repeat=3) if all(array(d, x))]


def ratios(d, x, y):
    # Moving along y, return multiplicities of the forbidden parameters.
    return Counter(
        -b * pow(a, -1, d) % d
        for a, b in zip(array(d, y, 0), array(d, x), strict=True)
        if a
    )


def directions(d):
    return [(0, 0, 1), (0, 1, 0), (0, 1, d - 1), (1, 0, 0), (1, 0, d - 1)] + [
        (0, 1, t) for t in range(1, d - 1)
    ]


def flag(d, P):
    paths = directions(d)
    row = Counter()
    bad = []
    for x in P:
        for i, v in enumerate(paths):
            t = ratios(d, x, v)
            if max(t.values()) == 1:
                assert len(t) == (4 if i < 5 else 6)
                row[i] += 1
                break
        else:
            bad.append(x)
    return row, bad


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def masks(d, P, x):
    return {
        sum(1 << j for j, y in enumerate(P) if (dot(y, u) - dot(x, u)) % d == 1): u
        for u in product(range(d), repeat=3)
        if any(u)
    }


def short(d, P, x, limit):
    tests = masks(d, P, x)

    def dfs(need, left):
        if not need:
            return []
        pool = {m & need: u for m, u in tests.items() if m & need}
        keys = sorted(pool, key=int.bit_count, reverse=True)
        if not keys or left * keys[0].bit_count() < need.bit_count():
            return None
        i = min(
            (i for i in range(len(P)) if need >> i & 1),
            key=lambda j: sum(1 for m in keys if m >> j & 1),
        )
        seen = []
        for mask in keys:
            if not (mask >> i) & 1 or any(z & mask == mask for z in seen):
                continue
            seen.append(mask)
            r = dfs(need ^ mask, left - 1)
            if r is not None:
                return [pool[mask], *r]
        return None

    r = dfs((1 << len(P)) - 1 - (1 << P.index(x)), limit)
    assert r and [y for y in P if all((dot(y, u) - dot(x, u)) % d != 1 for u in r)] == [
        x
    ]
    return r


def ranks(d, P, limit):
    base = {}
    out = []
    for s in range(limit + 1):
        for i in range(s + 1):
            for j in range(s - i + 1):
                v = [b**i * c**j * h ** (s - i - j) % d for b, c, h in P]
                for k in range(len(v)):
                    r = v[k]
                    if r:
                        if k not in base:
                            base[k] = [t * pow(r, -1, d) % d for t in v]
                            break
                        v = [(a - r * b) % d for a, b in zip(v, base[k], strict=True)]
        out.append(len(base))
    return out


def chart(d):
    P = points(d)
    L = 3 * d - 11
    flags, bad = flag(d, P)
    assert not bad or d == 5
    return {
        "size": len(P),
        "L": L,
        "candidates": directions(d),
        "first": flags,
        "ranks": ranks(d, P, L) if d <= 7 else None,
        "residual": [[x, short(d, P, x, L)] for x in bad],
    }


def run():
    return {d: chart(d) for d in (5, 7, 11, 13)}


if __name__ == "__main__":
    emit(run)

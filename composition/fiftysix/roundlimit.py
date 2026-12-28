"""Sharp asymptotic batch constant for the two LV prefix families."""

from collections import Counter
from functools import cache
from itertools import product

from ..fortyseven.common import past


def activate(m, s, d, L, B):
    # m remaining. s=twice known length less query count. d is the
    # final verification length if we terminate at the current position.
    if s < L or m < 3:
        return 1, False
    if d > s - 4:
        return min(B, m), True
    return (2 if s == L else 3), False


def batch(w, k, chain):
    if chain:
        return tuple(w + "0" * i + "1" for i in range(k))
    return tuple(
        w + format(i, f"0{j}b") for j in range(1, k + 1) for i in range(1, 1 << j, 2)
    )


def block(m, L, B, observe):
    """Output a verified prefix, or None if the one lie was used."""
    assert B <= L and B >= 1
    w = ""
    d = s = 0
    while len(w) < m:
        k, chain = activate(m - len(w), s, d, L, B)
        panel = batch(w, k, chain)
        answers = observe(panel)
        if chain:
            if -1 in answers or sum(answers) > 1:
                return None
            b = "0" * k if not any(answers) else "0" * answers.index(1) + "1"
        else:
            b = next((v for v in patterns(k) if patterns(k)[v] == answers), None)
            if b is None:
                return None
        w += b
        s += 2 * len(b) - len(panel)
        d = len(w) - max(0, w.rfind("1"))
        assert d <= s
    mark = tuple(w[:j] + "1" for j in range(m - d, m))
    reply = observe(mark)
    return w if reply == tuple(map(int, w[-d:])) else None


@cache
def patterns(k):
    return {
        w: tuple(int(w.startswith(v)) for v in batch("", k, False))
        for w in map("".join, product("01", repeat=k))
    }


def envelope(m, L, B):
    @cache
    def worst(r, s, d):
        assert 0 <= d <= s
        if not r:
            return 1, d
        k, chain = activate(r, s, d, L, B)
        q = k if chain else (1 << k) - 1
        T = [worst(r - k, s + 2 * k - q, d + k)]
        if chain:
            T.extend(worst(r - j, s + 2 * j - q, 1) for j in range(1, k + 1))
        else:
            T.extend(worst(r - k, s + 2 * k - q, z) for z in range(1, k + 1))
        return 1 + max(x for x, _ in T), q + max(y for _, y in T)

    value = worst(m, 0, 0)
    count = worst.cache_info().currsize
    worst.cache_clear()
    return [m, L, B, *value, count]


def replays(m, L, B):
    out = Counter()
    for j in range(1 << m):
        w = format(j, f"0{m}b")
        for t in range(-1, 2 * m):
            for flag in range(1 + (t >= 0)):
                reads = []

                def observe(panel, reads=reads, flag=flag, t=t, w=w):
                    row = []
                    for v in panel:
                        b = int(w.startswith(v))
                        row.append((-1 if flag else 1 - b) if len(reads) == t else b)
                        reads.append(v)
                    return tuple(row)

                result = block(m, L, B, observe)
                assert len(reads) <= 2 * m
                if t >= len(reads):
                    continue
                if result is None:
                    assert t >= 0
                else:
                    assert result == w
                out[t < 0, flag, result is None] += 1
    return [[*row, p] for row, p in sorted(out.items())]


def rank_table(h):
    # For every rank cap track cuts and surviving root rank jointly.
    rows = []
    for r in range(h + 1):
        prev = {0: 0}
        for t in range(1, h + 1):
            cur = {}
            for (a, x), (b, y), left, right in product(
                prev.items(), prev.items(), range(2), range(2)
            ):
                p, q = (-1 if left else a), (-1 if right else b)
                u = p + 1 if p == q >= 0 else max(p, q)
                if u <= r:
                    charge = x + y + left + right
                    cur[u] = min(cur.get(u, charge), charge)
            prev = cur
            if t >= r:
                assert min(cur.values()) == (1 << (t - r)) - 1
                assert [z for z, c in cur.items() if c == min(cur.values())] == [r]
        rows.append([r, sorted(prev.items())])
    return rows


def run(times, inputs):
    ext = past(55, "treebatch")["extension"]
    assert {v[0] for v in ext} == {6650, 7164}
    for _, h, _, _, cert, reads, rounds, *rest in ext:
        assert (cert, reads, rounds) == (2 * h + 6, 2 * h + 7, 5)
    examples = [
        envelope(m, L, B)
        for m, L, B in [(8, 4, 2), (27, 13, 3), (64, 20, 4), (125, 29, 5)]
    ]
    assert all(v[4] == 2 * v[0] for v in examples)
    lower = [[h, (2 * h + 3) // 5] for h in (100, 1000, 10000)]
    return {
        "masks": ext,
        "cuts": rank_table(12),
        "certified": examples,
        "lower": lower,
        "scripts": replays(8, 4, 2),
    }

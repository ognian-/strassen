"""First attainment of minimum lost dates among all 2^30 periodic competitors."""

from collections import Counter
from functools import cache
from math import comb

from .gaps import INFTY, UNIVERSE, loss, schedule, witness


@cache
def members(r):
    return sum(1 << j for j, c in enumerate(schedule(30)[1:]) if (c >> (r - 1)) & 1)


def interval(l, X, Y):
    """E has size l, with X,Y indicating differences at 30 and 15."""

    @cache
    def cost(n, u):
        A, B, C, D, *_ = schedule(n)[1:]
        x = n // 30 * X
        y = (n + 15) // 30 * Y
        return sum(
            max(0, c.bit_count() + 1 - u - i)
            for c, i in zip((A, B, C, D), (0, 0, x, y), strict=True)
        )

    # Keys track count of equalities, shared membership, best hole count and date.
    S = {(0, 63, INFTY, 0): (1, 0)}
    for r in range(1, 31):
        f = members(r)
        nxt = {}
        for (u, m, k, d), (number, e) in S.items():
            for a in range(2):
                if (r == 30 and a == X) or (r == 15 and a == Y):
                    continue
                v = u + a
                if v > l or v + 30 - r < l:
                    continue
                g = m & f if a else m
                t = (k, d)
                if not g:
                    t = min(t, (cost(r, v), r))
                # Conditional on success on the first lap. If it never
                # happens this candidate is discarded at the last step.
                if r < 30 and l < 12:
                    t = min(t, (cost(r + 30, v + l), r + 30))
                state = (v, g, *t)
                word = e | (a << (r - 1))
                old, prior = nxt.get(state, (0, word))
                nxt[state] = (old + number, min(prior, word))
        S = nxt
    total = Counter()
    examples = {}
    for (u, g, k, d), (number, e) in S.items():
        assert u == l
        state = (k, d) if not g else (INFTY, 0)
        h = UNIVERSE ^ e
        assert loss(h) == state
        total[state] += number
        examples[state] = min(h, examples.get(state, h))
    return total, examples


def run(times=None, inputs=None):
    counts = Counter()
    examples = {}
    for l in range(31):
        n = 0
        for x in range(2):
            for y in range(2):
                M, W = interval(l, x, y)
                counts.update(M)
                for k, v in W.items():
                    examples[k] = min(v, examples.get(k, v))
                n += sum(M.values())
        assert n == comb(30, l)
    rows = []
    for k, d in sorted(counts):
        h = examples[k, d]
        rows.append([k, d, counts[k, d], h, [] if d == 0 else witness(h, d)])
    assert sum(counts.values()) == 1 << 30
    return rows

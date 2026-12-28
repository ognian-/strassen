"""One outside loan and two permanent substitutions under a public obligation."""

from collections import Counter
from itertools import pairwise

from ..fiftyfour._borrow import Routes
from ..fiftyfour._dates import read
from ..fiftythree.owners import sources
from ..fortyseven.common import past
from .carrypair import qualify
from .gateproof import bits, names


def trace(B, path):
    Q = B.P[:]
    out = []
    for h, v in path:
        Q[h] = v
        x = read(Q, B.H, B.initial)
        if x is None:
            return None
        out.append([h, v, *x])
    return out


def allowed(out):
    return not any(x[3] and not y[3] for x, y in pairwise(out))


def fresh(B, m, avoid):
    return next((v for v in B.unused[m] if v not in avoid), None)


def exercise(B, g):
    qualify(B, g)
    key = bits(73, 119, 189, 149, 164)
    P = B.P
    for h, x in enumerate(P):
        if B.H[x] & key:
            assert all(B.own[h] & ~m for m in B.unused)
    assert all(B.H[P[h]].bit_count() == 1 for h in (81, 82))
    slots = []
    for m in B.unused:
        if not m & key:
            continue
        v = B.unused[m][0]
        for h in range(83):
            if B.own[h] & ~m:
                continue
            if trace(B, [[h, v]]):
                slots.append((h, m, v))
    labels = Counter()
    records = Counter()
    examples = {}
    for h, r, v in slots:
        for i in range(83):
            if h == i or i < 81 and not B.own[i] & r:
                continue
            for m in B.unused:
                if B.own[i] & ~(m | r):
                    continue
                if i < 81 and not B.own[i] & ~m:
                    continue
                a = fresh(B, m, {v})
                if a is None or trace(B, [[i, a]]):
                    continue
                if not trace(B, [[h, v], [i, a]]):
                    continue
                labels[h, r, i, m] += 1
                for n in [*B.unused, -1]:
                    b = P[i] if n == -1 else fresh(B, n, {a, v})
                    if b is None:
                        continue
                    Z = m | B.H[b]
                    if B.own[i] & ~Z:
                        continue
                    for j in range(83):
                        if j in (h, i) or B.own[j] & ~Z:
                            continue
                        path = trace(B, [[h, v], [i, a], [j, b], [h, P[h]]])
                        if not path:
                            continue
                        if allowed(path):
                            records[0, 0] += 1
                            continue
                        steps = trace(B, [[j, v], [i, a], [j, b]])
                        assert steps and allowed(steps)
                        p, q = (max(t[2] for t in s) for s in (path, steps))
                        assert q <= p
                        records[p, q] += 1
                        examples.setdefault((p, q), [path, steps])
    fees = past(55, "longdates")[g]["fees"]
    old = past(55, "peakdates")[g]["price"]
    return {
        "first": [[h, names(r)] for h, r, _ in slots],
        "second": [[h, names(r), i, names(m)] for h, r, i, m in labels],
        "last": sorted(records.items()),
        "examples": sorted(examples.items()),
        "short": sum(m for (_, d, _, _), m in fees if d <= 4),
        "floor": sum(m for (_, d, p, c), m in fees if d <= 4 and c == p),
        "better": sum(m for (_, d, p, c, q), m in old if d == 3 and c > q == p),
    }


def run(times, inputs):
    P, L = sources()
    return [exercise(Routes(P, F), g) for g, F in enumerate(L)]

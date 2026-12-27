"""Price legal substitutions with helpers at every endpoint through step four."""

from collections import Counter
from itertools import combinations, pairwise

from ..fiftyfour._borrow import Routes
from ..fiftyfour._dates import kind, read, shortest
from ..fiftyfour.loan import rescue
from ..fiftythree.owners import sources
from ..fortyseven.common import past


def replay(B, path):
    Q = B.P[:]
    records = []
    for i, x in path:
        if Q[i] == x:
            return
        Q[i] = x
        if not (v := read(Q, B.H, B.initial)):
            return
        records.append([i, x, *v])
    return max(r[2] for r in records), records


def helper(B, i, j, e, floor, best):
    # When no direct order works, the outside substitution has to be
    # installed before either direct change and removed after both.
    a, b = B.final(i, j, e)
    result = None
    for g, h, x, y in ((i, j, a, b), (j, i, b, a)):
        if x == B.P[h]:
            continue
        for z in B.supply(B.own[g] & ~B.H[x]):
            v = next((v for v in B.unused[z] if v not in (x, y)), None)
            if v is None:
                continue
            for k in B.helpers[z]:
                if k in (i, j):
                    continue
                path = [(k, v), (g, x), (h, y), (k, B.P[k])]
                if (r := replay(B, path)) and r[0] < best:
                    best = r[0]
                    result = r
                    if best == floor:
                        return result
    return result


def examples(B, i, j, e, prev):
    rec = B.concrete(i, j, e, prev)
    assert rec[0][:2] == [B.P[i], B.P[j]]
    path = []
    for a, b in pairwise(rec):
        k = int(a[0] == b[0])
        path.append(((i, j)[k], b[k]))
    return replay(B, path)


def report(B, index):
    dist = Counter()
    counts = Counter()
    samples = {}
    priorities = Counter()
    long = []
    tags = Counter()
    moves = []
    digits = sorted(B.unused)
    swaps = {
        (i, j): (len(path), path)
        for i, j, _, path, *_ in past(54, "swaptime")[index]["swaps"]
    }

    def code(t):
        return t if t < 0 else digits.index(t)

    for i, j in combinations(range(83), 2):
        T = B.table(i, j)
        D, _W = shortest(T)
        bands = {}
        amax = max(z[1] for z in T.values())
        for e, (m, b, free, t) in T.items():
            u, v = e
            if u == -1 or v == -2:
                continue
            k = kind(*e)
            borrowed = None
            if e not in D:
                if k == 2:
                    d, path = swaps[i, j]
                    if d > 4:
                        counts[k, d] += m
                        continue
                    assert False
                borrowed = helper(B, i, j, e, b, 224)
                if not borrowed:
                    path = rescue(B, i, j, e, tags)
                    d = len(path)
                    assert d >= 5
                    trace = replay(B, path)
                    assert trace
                    counts[k, d] += m
                    long.append([i, j, code(u), code(v), m, b, free, d, trace[0]])
                    continue
                d = 4
                best = borrowed[0]
                cap = best
                alt = 0
            else:
                d = D[e]
                assert 2 <= d <= 4
                if k == 2:
                    assert d == swaps[i, j][0]
                cap = b
                while cap <= amax:
                    if cap not in bands:
                        bands[cap] = shortest(T, limit=cap)
                    if bands[cap][0].get(e, 99) == d:
                        break
                    cap += 1
                best = cap
                if d == 4 and k < 2 and best > b:
                    borrowed = helper(B, i, j, e, b, best)
                    if borrowed:
                        best = borrowed[0]
                alt = 0
                if d <= 3 and best > b:
                    # Only one extra edit. If four suffice with one
                    # helper, the fixed dates are both changed directly.
                    alt = min(
                        (
                            w
                            for w in range(b, best + 1)
                            if bands[w][0].get(e, 99) <= d + 1
                        ),
                        default=best,
                    )
                    if d == 3 and k < 2 and alt > b:
                        r = helper(B, i, j, e, b, alt)
                        if r:
                            alt = r[0]
                    if alt < best and d == 2:
                        a, c = B.final(i, j, e)
                        key = (i, j, a, c)
                        if not moves or key < moves[0]:
                            small = examples(B, i, j, e, bands[best][1])
                            big = examples(B, i, j, e, bands[alt][1])
                            assert small[0] == best and big[0] == alt
                            moves = [key, small, big]
            counts[k, d] += m
            p = k, d, b, best, alt
            dist[p] += m
            if free:
                priorities[p] += m
            if p not in samples:
                result = borrowed or examples(B, i, j, e, bands[best][1])
                assert result[0] == best and len(result[1]) == d
                samples[p] = [i, j, result[1]]
    assert (
        sorted([[list(key), value] for key, value in counts.items() if key[0] != 2])
        == past(54, "loan")[index]["all"]
    )
    assert sum(counts[2, d] for d in range(15)) == len(swaps)
    return {
        "price": sorted(dist.items()),
        "all": sorted(counts.items()),
        "free": sorted(priorities.items()),
        "samples": sorted(samples.items()),
        "first": moves,
        "long": long,
    }


def run(times, inputs):
    P, L = sources()
    return [report(Routes(P, F), i) for i, F in enumerate(L)]

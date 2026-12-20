"""One ordered pair before all local choices. Use actual binary flags and exact moments."""

import json
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import permutations

from ..eleven.digits import layers
from ..eleven.transport import data
from ..geometry import basis
from ..twelve import union as u


def orthogonal(rows, n):
    pivots = sorted(basis(rows))
    free = set(range(n)) - {m.bit_length()-1 for m in pivots}
    out = []
    for i in sorted(free):
        v = 1 << i
        for m in pivots:
            v |= ((v & m).bit_count() & 1) << (m.bit_length()-1)
        assert not any((v & x).bit_count() & 1 for x in rows)
        out.append(v)
    return tuple(out)


def flag(rows):
    # Store each cut by its annihilator. A prefix is a descending filtration.
    result = tuple(tuple(basis(v)) for v in rows)
    assert all(len(basis(x+y)) == len(y) for x, y in zip(result, result[1:]))
    return result


@cache
def pair(left, right, n):
    """Integer numerator of the normalized squared flag distance."""
    a = [n-len(v) for v in left]
    b = [n-len(v) for v in right]
    both = [[n-len(basis(x+y)) for y in right] for x in left]
    d = sum((2*j+1)*v for cuts in (a,b) for j, v in enumerate(cuts))-2*sum(map(sum, both))
    assert d >= 0
    return d, [a,b,both]


def second_moments(distribution):
    """An independent pair of draws and a copied draw at scale log(2)."""
    total = sum(distribution.values())
    first = sum(Fraction(2)**x * w for x,w in distribution.items())/total
    shared = sum(Fraction(2)**(2*x) * w for x,w in distribution.items())/total
    assert (shared == first**2) == (len(distribution) == 1) and shared >= first**2
    return [str(first), str(first**2), str(shared)]


def assess(n, pairs, trials):
    # Each context has equally many reveals. For a fixed left flag, the
    # right flag may move. No reoptimization occurs in an individual increment.
    rows = []
    for context, weight, before, branches in trials:
        assert weight > 0
        for reveal, after in branches:
            pre = [pair(before[i], before[j], n)[0] for i,j in pairs]
            post = [pair(before[i], after[j], n)[0] for i,j in pairs]
            rows.append((context, weight, reveal, pre, post))

    def choose(batches, col):
        cost = [sum(t[1]*t[col][j] for t in batches) for j in range(len(pairs))]
        return min(cost), [j for j,v in enumerate(cost) if v == min(cost)]

    def minima(col):
        local = sum(t[1]*min(t[col]) for t in rows)
        by_context = sum(choose([q for q in rows if q[0] == c], col)[0] for c,*_ in trials)
        prior, winners = choose(rows, col)
        assert local <= by_context <= prior
        return [local, by_context, prior, winners]

    base, result = minima(3), minima(4)
    selected = result[-1][0]
    i, j = pairs[selected]
    dist = Counter()
    witnesses = []
    for context, wt, before, branches in trials:
        old, cuts = pair(before[i], before[j], n)
        for reveal, after in branches:
            new, changed = pair(before[i], after[j], n)
            assert cuts[0] == changed[0]
            dist[old-new] += wt
            witnesses.append([context, reveal, old-new, cuts, changed])
    assert sum(x*v for x,v in dist.items()) == (
        sum(q[1]*q[3][selected] for q in rows)-result[2])
    return dict(ambient=n, weight=dist.total(), pairs=pairs, branches=rows, before=base,
                after=result, common=[i,j], cuts=witnesses,
                increment=sorted(dist.items()), moments=second_moments(dist))


def digits(chart):
    loops = chart["loops"]
    n = len(loops)
    readings = {b: u.observe(loops, b) for b in (*u.BASES, *u.EXTRA)}
    @cache
    def observed(ids):
        rows = [v for i in ids for v in readings[i]]
        a = u.flags(u.reduce_flags(rows, depth=3))
        other, _ = layers(rows, n)
        assert u.same(a, other)
        return flag(a)

    excess = Counter()
    def cases(common):
        contexts = []
        def profiles(extra):
            result = {}
            for i in u.BASES:
                ids = (i, *extra)
                joint = observed(ids)
                separate = flag(zip_flat([observed((k,)) for k in ids]))
                if common:
                    for level, (a, b) in enumerate(zip(joint, separate), 1):
                        assert len(basis(a+b)) == len(a)
                        if len(a) > len(b):
                            excess[level, len(a)-len(b)] += 1
                result[i] = joint if common else separate
            return result
        for c in u.EXTRA[:6]:
            contexts.append((c, len(readings[c]), profiles((c,)),
                             [(b, profiles((c,b))) for b in u.EXTRA[6:]]))
        return assess(n, list(permutations(u.BASES,2)), contexts)

    return dict(centre=chart["centre"], common=cases(True), separate=cases(False),
                failures=sorted(excess.items()))


def zip_flat(flags):
    return [sum(cuts, ()) for cuts in zip(*flags, strict=True)]


def overlaps(k, r, old, updated):
    columns, spaces, edges = data(r)
    n = 64
    dual = [tuple(basis(x)) for x in columns]
    for v, a in zip(dual, spaces):
        assert len(basis(list(orthogonal(v,n))+a)) == len(a)
    for (i,j), h in edges.items():
        assert n-len(basis(dual[i]+dual[j])) == len(h)
    pairs = sorted((i,j) for x,y in edges if len(spaces[x]) != len(spaces[y])
                   for i,j in ((x,y),(y,x)))
    contexts = []
    for v, a in enumerate(spaces):
        if len(a) != 18:
            continue
        def profiles(ambient):
            # Descend by the named reading after restricting to this context.
            return {i: flag((h, h+ambient, h+ambient+(r["reading"],))) for i,h in enumerate(dual)}
        choices = []
        for name, trial in (("XI", old), ("XII", updated)):
            frame = trial["frames"][v]
            assert len(basis(a+frame)) == 18 and len(basis(frame)) == 17
            choices.append((name, profiles(orthogonal(frame,n))))
        contexts.append((v, sum(v in edge for edge in edges), profiles(dual[v]), choices))
    return dict(trial=k, **assess(n, pairs, contexts))


def controls():
    lines = [flag(((m,),)) for m in (1,2,3)]
    three = [pair(lines[i], lines[j], 2) for i,j in permutations(range(3),2)]
    assert all(d == 2 and b[2] == [[0]] for d,b in three)
    coordinate = []
    for x in range(8):
        for y in range(8):
            cols = lambda m: flag(([1 << i for i in range(3) if not m >> i & 1],))
            d, _ = pair(cols(x), cols(y), 3)
            assert d == (x ^ y).bit_count()
            coordinate.append(d)
    return dict(lines=three, coordinate=coordinate, copied=second_moments(Counter({-1:1, 1:1})))


def run(times, inputs):
    def transport(number):
        return json.loads((inputs.parent/("campaign"+str(number))/"transport.json").read_text())
    ten, eleven, twelve = map(transport, (10,11,12))
    archive = dict(controls=controls(), parity=[digits(x) for x in u.charts()],
                   overlaps=[overlaps(k, r, eleven[k], twelve[k]) for k,r in ten.items() if not r["flat"]])
    pair.cache_clear()
    return archive

"""Orbit observations and a first test installed across price regimes."""

from collections import Counter
from itertools import product
from math import comb

from ..twentyeight import chiral
from ..twentynine.readings import p
from .common import earlier as old
from .common import old as previous


def instruments():
    v = next(r["counts"] for r in old("jones")["results"] if r["counts"])
    letters = chiral.fibres.LETTERS
    assert len(v) == 639
    contexts = []
    for i, x in enumerate(v):
        for e, s in product(range(2), repeat=2):
            z = Counter()
            for a, b in zip(letters, x, strict=True):
                z[a % 256] += b
            z[8] += e
            contexts.append((s, tuple(z[k] for k in (0, 1, 2, 4, 8, 16, 32, 64, 128))))
    reduced = sorted(set(contexts))

    def evaluate(f):
        parity = [
            sum(f[j] for j in range(256) if j.bit_count() % 2 == s) for s in (0, 1)
        ]
        return tuple(
            abs(
                parity[s]
                + sum(u * f[j] for j, u in zip((0, 1, 2, 4, 8, 16, 32, 64, 128), x))
            )
            for s, x in reduced
        )

    def score(i, p):
        bits = [i >> ((j + p) % 8) & 1 for j in range(8)]
        return -sum(
            comb(bits[j + 1 :].count(0) + 6, 7) for j, b in enumerate(bits) if b
        )

    probes = {}

    def add(name, cost, f):
        q = evaluate(f)
        if q not in probes or cost < probes[q][0]:
            probes[q] = (cost, name)

    for j in range(8):
        add(f"mark{j}", 9, [score(i, j) for i in range(256)])
    add("cyclic8", 8, [int(i.bit_count() == 1) for i in range(256)])
    # On a single-bit addition only the projected nine entries matter.
    seen = set()
    for i, (tag, cost, f) in enumerate(chiral.readers()):
        if cost > 9:
            continue
        key = (
            cost,
            tuple(f[j] for j in (0, 1, 2, 4, 8, 16, 32, 64, 128)),
            sum(f),
            sum(f[j] for j in range(256) if j.bit_count() % 2),
        )
        if key in seen:
            continue
        seen.add(key)
        add(str(i), cost, f)
    qs = sorted(probes, key=lambda a: probes[a])
    return qs, [probes[q] for q in qs]


def optical():
    qs, prices = instruments()
    n = len(qs[0])
    from .common import prev

    ref = prev("optics")["optical"]
    assert ref["labels"] == n and len(qs) == 114
    # Clean pair-prefix replies are the only ones with budget left.
    # An unrecognized pair is spent and the same two probes identify.
    by = []
    for q in qs:
        g = {}
        for i, z in enumerate(q):
            g.setdefault(z, []).append(i)
        by.append(g)

    def cell(i, j, t):
        spent = (set(by[i][qs[i][t]]) | set(by[j][qs[j][t]])) - {t}
        for z, q in enumerate(qs):
            if any(q[t] == q[x] for x in spent):
                continue
            groups = {}
            for x in sorted(spent):
                groups.setdefault(q[x], [t]).append(x)
            menu = []
            for key, vals in groups.items():
                a = next(
                    (
                        k
                        for k, r in enumerate(qs)
                        if len({r[x] for x in vals}) == len(vals)
                    ),
                    None,
                )
                if a is None:
                    break
                menu.append((key, a))
            else:
                return [z, menu]

    cases = []
    for i, j in ref["edges"]:
        for t in range(n):
            if cell(i, j, t) is None:
                cases.append([i, j, t])
                break
        else:
            cases.append([i, j, None])
    # For a given first answer, the second question may now depend
    # on the fibre. Two clean candidates need at least three reads.
    cheap = [q for q, (cost, _) in zip(qs, prices) if cost == 8]
    classes = Counter(zip(*cheap))
    repeated = {t for t, col in enumerate(zip(*cheap)) if classes[col] > 1}
    adaptive = []

    def first_bad(i, j, F):
        for t in F:
            if cell(i, j, t) is None:
                return t

    for i, groups in enumerate(by):
        for v, F in sorted(groups.items(), key=lambda g: -len(g[1])):
            F = [t for t in F if t in repeated]
            if not F:
                continue
            cuts = []
            for j, q in enumerate(qs):
                if len({q[t] for t in F}) != len(F):
                    continue
                t = first_bad(i, j, F)
                if t is None:
                    break
                cuts.append((j, t))
            else:
                adaptive.append([i, v, F, cuts])
                break
        else:
            adaptive.append([i, None])
    a, b = ref["fixed"][1:]
    assert all(f[1] is not None for f in adaptive)
    # On a clean prefix of length three in the restricted family, two
    # cheap queries would force two more expensive ones, exceeding 41.
    # Otherwise even the cheapest two remaining queries exceed 41.
    trials = Counter()
    x, y = sorted((a, b), key=lambda j: -prices[j][0])
    decode = {v: i for i, v in enumerate(zip(qs[x], qs[y]))}
    assert len(decode) == n
    for i in range(n):
        for fault in range(-1, 4):
            observed = []
            price = 0
            resolved = False
            for h in (x, y):
                reply = qs[h][i]
                if resolved:
                    price += prices[h][0]
                    observed.append(reply)
                    continue
                votes = [reply, reply]
                if fault >= 0 and fault // 2 == len(observed):
                    votes[fault % 2] += 1
                if votes[0] != votes[1]:
                    votes.append(reply)
                    resolved = True
                price += len(votes) * prices[h][0]
                observed.append(Counter(votes).most_common(1)[0][0])
            assert decode[tuple(observed)] == i
            trials[price] += 1
    return dict(
        repeated=len(repeated),
        adaptive=adaptive,
        cuts=cases,
        pair=[a, b],
        hist=sorted(trials.items()),
        labels=n,
    )


def phase():
    clocks, *_ = p.source()

    def maximum(costs, sign=1):
        return p.old.maximum(costs, clocks, sign)["polynomial"]

    out = []
    for fee, masks, overlap, regimes in previous("optics")["phase"]:
        ds = [
            [tuple(a - b for a, b in zip(row, opt)) for row in values]
            for _, opt, _, values in regimes
        ]
        # One public bit. Both non-equivalent interval cuts.
        for k in (1, 2):

            def opt(t):
                return maximum([maximum(q) for q in zip(*t)], -1)

            one = opt(ds)
            l, r = opt(ds[:k]), opt(ds[k:])
            out.append([fee, masks, k, one, maximum([l, r]), l, r])
    return out


def run(times, inputs):
    return dict(phase=phase(), optical=optical())

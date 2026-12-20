"""An edit separating optimum recovery from a high-order moment truncation."""

from collections import Counter
from math import comb
from string import ascii_lowercase
from time import perf_counter

from .. import chiral_pilot as ch
from ..twentytwo import all_masks
from ..twentytwo.comparisons import batch, direct, j
from ..twentytwo.representations import walsh


def cube():
    # Keep Q11 false throughout, with eight independent one-letter edits.
    q = j.p.point(0, 0, 11)
    tests = [1, 2, 7, 9, 11, 12, 13, 0]
    menu = []
    for s in range(256):
        a = list(q)
        for h in j.indices(s):
            a[ascii_lowercase.index("gfvibstw"[h])] += 1
        menu.append(tuple(a))
    data = batch(menu)
    assert j.failures(data[0], 256) == [
        1024 + sum(1 << tests[h] for h in j.indices(s)) for s in range(256)
    ]
    return tests, data


def price(data, mode, weights, order):
    flags, work = data[:2]
    selected = list(weights)
    m = [sum(((f >> k) & 1) << i for i, k in enumerate(selected)) for f in flags]
    z = [[weights[k] * x for x in data[mode][k]] for k in selected]
    return direct((m, work, z), order)


def coefficients(data, mode, weights):
    flags, work = data[:2]
    groups = j.grouped(work)
    failure = j.failures(flags, 256)

    def rows():
        for k, r in weights.items():
            for u, ids in groups.items():
                yield failure[k], u, r * sum(data[mode][k][i] for i in ids)

    return ch.coefficients(14, rows())


def optimal(data, mode, weights):
    a = coefficients(data, mode, weights)
    c, order, n = j.exact(14, [j.e.zeta(r)[::-1] for r in a])
    assert c == price(data, mode, weights, order)
    return [c, list(order), n]


def separate(tests, data, mode):
    diff = {i: (-1) ** i.bit_count() for i in range(256)}
    a = coefficients(data, mode, diff)
    currents = ch.upper(a)
    assert walsh(a) == currents
    counts = Counter()
    for s in range(1, 16384):
        entries = [currents[i][s] for i in j.indices(s)]
        counts[s.bit_count()] += sum(x != y for x, y in zip(entries, entries[1:]))
    first = min(i for i, v in counts.items() if v)
    assert first >= 7 and not ch.reference_cost(a)
    # Force Q11 first on both initial histories. Its price sees no parity.
    upper = sum(map(sum, data[mode]))
    bias = upper + 1
    histories = [
        Counter({i: 1 for i, v in diff.items() if v == sign}) for sign in [1, -1]
    ]
    for w in histories:
        w[0] += bias

    def delta(w):
        p = tests[:-1]
        return price(data, mode, w, p + [0, 10]) - price(data, mode, w, p + [10, 0])

    x, y = map(delta, histories)
    step = -delta({128: 1})
    assert x > y > 0 and step > 0
    repeat = 2 * step
    histories = [Counter({i: n * repeat for i, n in w.items()}) for w in histories]
    early = [optimal(data, mode, w) for w in histories]
    assert early[0] == early[1] and early[0][1][0] == 10

    # Add a common, positive batch. Centre the two remaining bills on opposite
    # sides of a tie. Each earlier singleton dominates the entire tail bill.
    future = Counter({128: x + y})
    bound = sum(
        n * sum(data[mode][k]) for w in [*histories, future] for k, n in w.items()
    )
    for i in reversed(range(7)):
        k = 1 << i
        future[k] = bound + 1
        bound += future[k] * sum(data[mode][k])
    updated = [w + future for w in histories]
    assert [delta(w) for w in updated] == [step * (x - y), -step * (x - y)]
    late = [optimal(data, mode, w) for w in updated]
    joint = optimal(data, mode, updated[0] + updated[1])
    gap = joint[0] - sum(r[0] for r in late)
    assert gap > 0 and all(r[1][:7] == tests[:7] for r in late)
    return dict(
        order=tests,
        first=first,
        nonzero=sorted(counts.items()),
        bias=bias,
        repeat=repeat,
        history=early,
        future=sorted(future.items()),
        after=late,
        joint=joint,
        gap=gap,
        contrasts=[delta(w) for w in updated],
    )


def run(times, inputs):
    # All labels admit a legal singleton failure with a strictly positive
    # private test. This finite check supplies the hypotheses of the general proof.
    g, roots, _ = j.p.graph()
    tests, data = cube()
    priv = []
    for i, w in enumerate(data[1]):
        f = sum(1 << k for k, x in enumerate(all_masks.residuals(1 << i)) if x)
        assert f == 1 << i
        j0 = len(g.nodes) + i
        assert [h for h, r in enumerate(data[1]) if r >> j0 & 1] == [i]
        priv.append([i, j0, min(r[j0] for r in data[2]), min(r[j0] for r in data[3])])
    out = {}
    for mode in [2, 3]:
        t = perf_counter()
        out[mode] = separate(tests, data, mode)
        times[mode] = perf_counter() - t
    return dict(private=priv, cases=out, adjacent=comb(14, 2) * 4096)

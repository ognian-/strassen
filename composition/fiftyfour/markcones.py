"""Every same-length request with distinct coordinates on each path."""

from collections import Counter

from ..fiftythree.marksprice import menus
from ._marks import classes, envelope, price, reach, tariff, threshold


def summarize(rows):
    W = []
    support = []
    pad = []
    for mode in range(3):
        L = tuple(tariff(r, mode) for r in rows)
        C = envelope(L)
        yes = [i for i, h in enumerate(L) if reach(h, C, False)]
        support.append(sum(1 << i for i in yes))
        unpadded = envelope(h for h in L if h[-2:] == (0, 0))
        pad.append(any(reach(L[i], unpadded, True) for i in yes if any(L[i][-2:])))
        W.append(L)
    gains = []
    for j, k in [(0, 1), (1, 2), (0, 2)]:
        Q = envelope(W[j])
        yes = any(reach(v, Q, True) for v in envelope(W[k]))
        gains.append(yes)

    # Disjoint optima for one extra physical gate. If the unique
    # zero-fee optimum gets this discount, test whether an undiscounted
    # code can win strictly over the entire discounted class elsewhere.
    winner = min(range(len(rows)), key=lambda i: rows[i][0])
    assert sum(r[0] == rows[winner][0] for r in rows) == 1
    disjoint = gains[0]
    if rows[winner][3]:
        C = envelope(v for v, r in zip(W[0], rows) if r[3])
        disjoint = any(reach(v, C, True) for v, r in zip(W[0], rows) if not r[3])
    return tuple(support), tuple(pad), tuple(gains), disjoint


def run(times, inputs):
    result = []
    for P, R in menus():
        G = classes(P, R)
        hist = Counter()
        pay = Counter()
        at = Counter()
        plans = Counter()
        first = {}
        for B, (*count, T) in G.items():
            support, pad, gains, change = summarize(B)
            assert not change or gains[0]
            assert gains[2] == (gains[0] or gains[1])
            t = min(i for i, v in enumerate(count) if v)
            for i, n in enumerate(count):
                if n:
                    hist[i, *map(int, gains), int(change)] += n
                    pay[i, *map(int, pad)] += n
            plans[support] += sum(count)
            for j, k, active in [(0, 1, gains[0]), (1, 2, gains[1])]:
                if active and (j, k) not in first:
                    v = threshold(B, j, k)
                    assert v
                    d, no, x = v
                    before = min(price(tariff(r, j), x) for r in B)
                    after = min(price(tariff(r, k), x) for r in B)
                    assert after < before
                    first[j, k] = [
                        T,
                        str(d),
                        no,
                        list(map(str, x)),
                        str(before),
                        str(after),
                    ]
            # Every profile is checked by explicit elimination on the
            # strict improvement region at the first possible edit radius.
            if t <= 2:
                for j, k, g in [(0, 1, gains[0]), (1, 2, gains[1])]:
                    v = threshold(B, j, k)
                    assert bool(v) == g
                    if v:
                        for i, c in enumerate(count[:3]):
                            if c:
                                at[j, k, i, str(v[0])] += c
        result.append(
            {
                "P": P,
                "groups": len(G),
                "N": sum(hist.values()),
                "census": sorted(hist.items()),
                "forced_padding": sorted(pay.items()),
                "supports": sorted(plans.items()),
                "early": sorted(at.items()),
                "witness": sorted(first.items()),
            }
        )
        reach.cache_clear()
    return result

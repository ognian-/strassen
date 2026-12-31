"""One common placement at 572 once the distances and forced contacts pass."""

import json
from argparse import ArgumentParser
from collections import Counter
from functools import cache
from itertools import accumulate, chain, combinations, product
from pathlib import Path

from ..fiftyfour.rulers import verify
from ..fiftynine._jacobitails import critical
from ..fiftysix.tailguard import arrange, palettes, plausible


def inventory(d):
    return tuple(i for i, t in enumerate(d, 1) if not t)


def width(g):
    return sum(g) + len(g)


def splits(g):
    """Both nonempty sides, up to exchanging the sides."""
    H = width(g)
    out = {}
    for n in range(1, len(g) // 2 + 1):
        for v in combinations(g, n):
            u = tuple(x for x in g if x not in v)
            s = width(v)
            if s > H - s:
                s, v, u = H - s, u, v
            out.setdefault(s, []).append((v, u))
    return out


def prove(g, mixed):
    """Find one split per shift, robust under the mark adversary on both seams."""
    calls = 0

    @cache
    def robust(side, two):
        def attack(Q, used, left):
            nonlocal calls
            calls += 1
            w = arrange(side, used)
            if w is None:
                return False
            hits = w & left
            while hits:
                a = hits & -hits
                hits -= a
                left ^= a
                T = Q + (a.bit_length() - 1,)
                if plausible(T, g, two) and not attack(T, used | a, left):
                    return False
            return True

        return attack((), 0, (1 << width(side)) - 1)

    H = width(g)
    orders = splits(g)
    good = []
    bad = []
    for s in range(2, H - 1):
        choices = orders.get(min(s, H - s), ())
        for u, v in choices:
            if s > H - s:
                u, v = v, u
            if robust(u, mixed) and robust(v, False):
                good.append([s, sum(1 << (i - 1) for i in u)])
                break
        else:
            bad.append(s)
    return {
        "gaps": list(g),
        "twoPieceFirst": mixed,
        "givenShifts": good,
        "unused": bad,
        "calls": calls,
    }


def sites(w, first=0):
    return set(accumulate(w, initial=first))


def tail(bag, start, fixed):
    marks = sum(
        1 << ((v + 286) % 572 - start)
        for v in fixed
        if start <= (v + 286) % 572 < start + width(bag)
    )
    w = arrange(bag, marks)
    if w is None:
        return None
    t = 0
    order = []
    while w:
        x = (w & -w).bit_length()
        assert w & (1 << x)
        order.append(x - t - 1)
        w ^= 3 << (x - 1)
        t = x
    order.append(width(bag) - t - 1)
    assert sorted(order) == sorted(bag)
    return [[x] for x in order]


def contacts(order):
    u = 0
    A = set()
    for w in order:
        A |= sites(w, u)
        u += sum(w) + 1
    assert u == 572
    return sorted(a for a in A if a + 286 in A)


def try_order(core, g):
    """Physical step alone. The entry point lift checks distances separately."""
    if sum(critical(572, core)) > 1:
        return "forced", None
    b = len(core)
    top = max(core, key=sum)
    x = sum(top)
    if b == 1 or (b == 2 and x < 284):
        for signs in product((1, -1), repeat=b):
            w = [p[::k] for p, k in zip(core, signs, strict=True)]
            fixed = sites(w[0])
            if b == 2:
                fixed |= sites(w[1], sum(w[0]) + 1)
            v = tail(g, 572 - width(g), fixed)
            if v is not None and len(contacts(w + v)) <= 1:
                return "compact", w + v
        raise AssertionError("no compact lift")
    p = top if x >= 284 else min(core, key=len)
    others = sorted((w for w in core if w != p), key=sum, reverse=True)
    tag = "fewest" if x < 284 else ("outside" if x == 284 else "span")
    for signs in product((1, -1), repeat=b - 1):
        w = [q[::k] for q, k in zip(others, signs, strict=True)]
        for opts in splits(g).values():
            for pair in opts:
                for U, V in (pair, pair[::-1]):
                    a = sum(p) + 1
                    h = a + width(U)
                    F = sites(p) | {a, h - 1, 571}
                    for q in w:
                        F |= sites(q, h)
                        h += sum(q) + 1
                    F.add(h)
                    if sum(v + 286 in F for v in F) > 1:
                        continue
                    u, v = tail(U, a, F), tail(V, h, F)
                    if u is not None and v is not None:
                        order = [p, *u, *w, *v]
                        if len(contacts(order)) <= 1:
                            return tag, order
    raise AssertionError("no split lift")


def lift(core):
    """Input is the proposed nonsingleton paths. Return one common marked replay."""
    core = [list(w) for w in core]
    assert 1 <= len(core) <= 3 and all(len(w) >= 3 for w in core)
    g = tuple(sorted(set(range(1, 34)) - set(chain.from_iterable(core))))
    assert len(g) + len(core) == 11
    assert sorted(chain.from_iterable(core + [g])) == list(range(1, 34))
    distances = [
        b - a for w in core for a, b in combinations(accumulate(w, initial=0), 2)
    ] + list(g)
    assert len(set(distances)) == len(distances)
    _, order = try_order(core, g)
    return None if order is None else verify(33, 572, order)


def relaxed():
    """Branch controls with real gap counts but deliberate distance collisions."""
    for b in (1, 2, 3):
        g = tuple(range(1, 12 - b))
        a = list(range(12 - b, 34))
        a = a[::2] + a[1::2]
        if b == 1:
            yield g, [a]
            continue
        if b == 2:
            yield g, [a[:12], a[12:]]
        else:
            a = a[::2] + a[1::2]
            yield g, [a[:8], a[8:17], a[17:]]
        for x in (28, 29, 30):
            w = [15, 16, *range(18, 28), x]
            r = [i for i in sorted(a) if i not in w]
            yield g, [w, r] if b == 2 else [w, r[:6], r[6:]]
        w = list(range(17, 34))
        r = [i for i in sorted(a) if i not in w]
        yield g, [w, r] if b == 2 else [w, r[:4], r[4:]]


def run():
    data = {}
    for b in (2, 3):
        G = Counter()
        for d, a in palettes(b):
            g = inventory(d)
            G[g] += 1
            ends = [i for i, t in enumerate(d, 1) if t == 1]
            if b == 2:
                assert sum(ends[-2:]) + sum(a[-10:]) < 568
                assert set(range(34, width(g) - 5)) <= set(a)
            else:
                assert set(range(34, 54)) <= set(a)
                assert min(i for i, t in enumerate(d, 1) if t) >= 7
        ordinary = [prove(g, False) for g in sorted(G)]
        mixed = [prove(g, True) for g in sorted(G)] if b == 3 else []
        assert min(len(r["givenShifts"]) for r in ordinary) >= (51 if b == 2 else 41)
        if b == 3:
            assert min(len(r["givenShifts"]) for r in mixed) >= 39
        data[str(b)] = {
            "palettes": sum(G.values()),
            "one": ordinary,
            "mixed": mixed,
        }
    controls = []
    for g, core in relaxed():
        ds = Counter(
            b - a for w in core for a, b in combinations(accumulate(w, initial=0), 2)
        )
        ds.update(g)
        assert max(ds.values()) >= 2
        tag, order = try_order(core, g)
        controls.append(
            {
                "core": core,
                "path": tag,
                "collision": min(v for v, f in ds.items() if f > 1),
                "contactTest": critical(572, core),
                "order": order,
                "antipodes": None if order is None else contacts(order),
            }
        )
    data["deliberateDistanceCollisions"] = controls
    return data


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")

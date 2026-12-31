"""Labelled resolution probes for LX. All subsets are bit masks."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import comb, gcd


def sub(mask):
    initial = mask
    while mask:
        yield mask
        mask = (mask - 1) & initial
    yield 0


def bits(mask):
    while mask:
        a = mask & -mask
        yield a
        mask ^= a


def rank(columns):
    piv = {}
    for col in columns:
        cur = dict(col)
        while cur:
            j = max(cur)
            if j not in piv:
                piv[j] = cur
                break
            c = piv[j]
            a, b = cur[j], c[j]
            cur = {
                i: w
                for i in cur.keys() | c.keys()
                if (w := b * cur.get(i, 0) - a * c.get(i, 0))
            }
            z = gcd(*cur.values())
            if z > 1:
                cur = {k: v // z for k, v in cur.items()}
    return len(piv)


@cache
def reduced(faces):
    if not faces:
        return ()
    ans = Counter(f.bit_count() for f in faces)
    boundaries = [
        tuple((f ^ i, (-1) ** k) for k, i in enumerate(bits(f))) for f in faces if f
    ]
    for h in range(1, max(ans) + 1):
        m = rank([col for col in boundaries if len(col) == h])
        ans[h] -= m
        ans[h - 1] -= m
    return tuple((d, f) for d, f in sorted(ans.items()) if f)


def families(n):
    def generate(masks, each):
        yield each
        for i, k in enumerate(masks):
            yield from generate([x for x in masks[i + 1 :] if x & k != k], each + (k,))

    yield from generate(list(range(1, 1 << n)), ())


def faces_at(n, edges, a):
    return tuple(
        s for s in sub((1 << n) - 1 - a) if not any((s | a) & e == e for e in edges)
    )


def vec(c, n):
    return tuple(c[i] for i in range(n + 1))


def at(n, edges, a):
    faces = faces_at(n, edges, a)
    total = Counter()
    if faces:
        for w in sub((1 << n) - 1 - a):
            for d, h in reduced(tuple(x for x in sub(w) if x in faces)):
                total[w.bit_count() - d] += h
    return vec(total, n)


def observe(n, edges):
    h = Counter()
    for a in range(1 << n):
        for i, z in enumerate(at(n, edges, a)):
            h[i] += (-1) ** a.bit_count() * z
    assert sum((-1) ** i * v for i, v in h.items()) == 0
    return vec(h, n)


def inventory(n):
    tab = Counter()
    examples = {}
    for e, m in classes(n):
        full = all(any(x & i for x in e) for i in bits((1 << n) - 1))
        v = observe(n, e)
        if not full:
            assert not any(v)
        z = (
            "absent"
            if not full
            else "visible"
            if v[0]
            else "rescued"
            if any(v)
            else "missed"
        )
        tab[z] += m
        if e and min(x.bit_count() for x in e) > 1:
            examples.setdefault(z, (e, v))
    return dict(tab), examples


def classes(n):
    from itertools import permutations

    actions = [
        tuple(sum(1 << p[j] for j in range(n) if v & (1 << j)) for v in range(1 << n))
        for p in permutations(range(n))
    ]
    pending = set(families(n))
    for e in sorted(pending):
        if e not in pending:
            continue
        orbit = {tuple(sorted(p[x] for x in e)) for p in actions}
        assert orbit <= pending
        pending -= orbit
        yield e, len(orbit)
    assert not pending


def signals(n, e):
    size = 1 << n
    parity = [(-1) ** a.bit_count() for a in range(size)]
    y = [int(any(t & a == t for t in e)) for a in range(size)]
    support = [w for w in range(1, size) if sum(parity[a] * y[a] for a in sub(w))]
    layers = {0}
    r = 0
    while size - 1 not in layers:
        new = {v | u for v in layers for u in support}
        if new <= layers:
            break
        layers |= new
        r += 1
    if size - 1 not in layers:
        r = None
    # Compare against a literal intersection of return sets.
    cuts = {sum(y[a & z] << a for a in range(size)): z for z in range(size)}
    plus = sum(int(p > 0) << i for i, p in enumerate(parity))
    minus = ((1 << size) - 1) ^ plus
    found = {(1 << size) - 1: ()}
    witness = None
    while found:
        nxt = {}
        for h, w in found.items():
            for m, k in cuts.items():
                link = h & m
                d = (link & plus).bit_count() - (link & minus).bit_count()
                if d:
                    witness = (w + (k,), d)
                    break
                if link != h and link:
                    nxt[link] = w + (k,)
            if witness:
                break
        if witness:
            break
        found = nxt
    assert (len(witness[0]) if witness else None) == r
    return support, witness


def labelled(n, edges):
    signed = Counter()
    hist = Counter()
    patterns = Counter()
    for a in range(1 << n):
        faces = faces_at(n, edges, a)
        val = Counter()
        for w in sub((1 << n) - 1 - a):
            for d, h in reduced(tuple(x for x in sub(w) if x in faces)):
                val[w.bit_count() - d, w] += h
        for x, z in val.items():
            signed[x] += (-1) ** a.bit_count() * z
        hist[at(n, edges, a)] += (-1) ** a.bit_count()
        patterns[tuple(sorted(val.items()))] += (-1) ** a.bit_count()
    return (
        [[*k, v] for k, v in sorted(signed.items()) if v],
        bool(any(hist.values())),
        bool(any(patterns.values())),
    )


def first_joint(e):
    sensors = {}
    # Read a particular minimal monomial after projecting away active labels.
    for a in range(32):
        projected = {g & ~a for g in e}
        if 0 not in projected:
            for g in projected:
                if all(h == g or h & g != h for h in projected):
                    sensors[g] = sensors.get(g, 0) | (1 << a)
    for k in range(1, len(e) + 1):
        for test in combinations(sorted(sensors), k):
            incidence = (1 << 32) - 1
            for g in test:
                incidence &= sensors[g]
            d = sum((-1) ** a.bit_count() for a in range(32) if incidence >> a & 1)
            if d:
                return test, d
    raise AssertionError(e)


def path(x):
    return int(bool(x & (x >> 1) & 7))


def two_steps():
    def block(x):
        return path(sum(path(x >> (4 * i)) << i for i in range(4)))

    witness = [51, 204, 51 << 8, 204 << 8]
    both = [i for i in range(65536) if all(block(i & cut) for cut in witness)]
    assert both == [65535]
    # Compute the entire support by a direct transform on the input table.
    t = list(map(block, range(65536)))
    for i in range(16):
        for j in range(65536):
            if 1 << i & j:
                t[j] -= t[j ^ (1 << i)]
    support = [i for i, y in enumerate(t) if y]
    external = 0x9009
    assert all((external & i).bit_count() <= 1 for i in support)
    return list(witness), len(support), max(t), min(t)


def catalogue():
    missing = []
    prices = Counter()
    for e, m in classes(5):
        _, witness = signals(5, e)
        if witness:
            prices[len(witness[0])] += m
        t = observe(5, e)
        if not any(t) and witness:
            marks, plain, full = labelled(5, e)
            missing.append([e, m, marks, plain, full, first_joint(e), witness])
    return {
        "by_axis": [inventory(n) for n in range(1, 6)],
        "misses": missing,
        "prices": sorted(prices.items()),
        "path": two_steps(),
    }


def geometric_return():
    from contextlib import redirect_stdout
    from io import StringIO

    import sympy as sp

    from ..context.irreducibility_check import chart

    # Verifies both symbolic identities on all fourteen and every return.
    with redirect_stdout(StringIO()) as captured:
        chart()
    assert "256 returns" in captured.getvalue()
    t, y, A, H, U, V = sp.symbols("t y q H U V")
    P = t * y * (2 * H + t * y)
    Q = A * y * (sp.Rational(4, 5) - y / 25)
    wr = P * sp.diff(Q, y) - Q * sp.diff(P, y)
    assert sp.expand(wr + t * A * y**2 * (2 * H / 25 + 4 * t / 5)) == 0
    S = P * Q.subs(y, V) - Q * P.subs(y, V)
    assert sp.expand(S + t * A * y * V * (V - y) * (2 * H / 25 + 4 * t / 5)) == 0
    tab = {}
    for m in range(16):
        a, b, c, d = [int(bool(m & (1 << i))) for i in range(4)]
        u = a * b
        v = a * c * d
        z = u + c * d
        f = int(bool(u or v))
        assert 2 * f == 2 * a * z - z * (z - 1)
        assert not f or (u + v > 0)
        obs = []
        for w in [[a, a, b, c * d], [1, 1, u, v]]:
            zeros = w.count(0)
            assert int(zeros < 2) == f
            obs.append(
                [sum(comb(zeros, j) * comb(j, k) for j in [0, 2, 4]) for k in range(5)]
            )
        tab[m] = (f, u, v, *obs)
    par = lambda m: (-1) ** m.bit_count()
    top = [
        [sum(par(m) * tab[m][l][i] for m in range(16)) for i in range(5)]
        for l in [3, 4]
    ]
    assert top == [[-1, -4, -6, -4, -1], [1, 2, 1, 0, 0]]
    assert (
        sp.expand(
            sum(par(m) * (U * r[1] + V * r[2]) ** 2 for m, r in tab.items()) - 2 * U * V
        )
        == 0
    )
    assert sum(par(m) * r[0] for m, r in tab.items()) == -1
    return {
        "top": top,
        "physical": [tab[i] for i in range(16)],
        "Jones": observe(4, (3, 13)),
    }


def run():
    return {"catalogue": catalogue(), "germ": geometric_return()}


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")

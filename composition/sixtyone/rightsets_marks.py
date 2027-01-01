"""Common fourth addresses and exact sibling minimization on all 162 histories."""

from functools import cache
from itertools import chain, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfour._warmplans import source
from ..fiftyseven.rightsets import read
from ..sixty.rightsets_marks import Game, cash, options
from .rightsets_common import emit


def catalogue(m):
    """Cheapest unmarked routes with up to one write. Retain all keep decisions."""
    legal = {z: t for z in m.masks for t in m.bins(z) if m.V & t == m.V}
    assert len(legal) == 31
    count = 0
    hit = []

    @cache
    def times(f, r):
        init = (1, 0, 3)
        best = 100
        keep = []

        def rec(w, c, d, P, K):
            nonlocal best, keep
            j = len(P)
            if j == 5:
                if sum(P) < best:
                    best = sum(P)
                    keep = []
                if sum(P) == best:
                    keep.append((P, K))
                return
            for k in range(4):
                p, q, _e, _, nc, nd = options(f[j], w, c, d, r[j], 5 - j, m.b, k, 0)
                if not q and sum(P) + p <= best:
                    rec(k, nc, nd, P + (p,), K + (k,))

        rec(*init, (), ())
        return best, keep

    def rec(g, F, R, U, L):
        nonlocal count
        if len(F) < 4:
            for z, t in legal.items():
                a = g & t
                if len(F) == 1 and z & U or z & ~L[-1] or g == a or m.disclosed(a):
                    continue
                rec(
                    a,
                    F + (z,),
                    R + (bool(z & U),),
                    z if z & U else z | U,
                    L + (m.live(a),),
                )
            return
        if g != m.V:
            return
        count += 1
        for y in (596, 636):
            Z = F + (y,)
            B = R + (bool(U & y),)
            best, keep = times(tuple(z & 768 for z in Z), B)
            raw = [(z & 255).bit_count() for z in Z]

            def gain(j, Z=Z, B=B):
                return [(0, 0)] + [
                    (r + 1, Z[j].bit_count() - (a ^ Z[j]).bit_count())
                    for r, a in enumerate(Z[:j])
                    if B[j - 1] and B[j] and cash(Z[j], a, L[j], m.b)
                ]

            for (u, p), (v, q) in product(gain(3), gain(4)):
                if u and v and u != v:
                    continue
                H = (18 if y == 596 else 20) - 2 * bool(u or v)
                assert best + sum(raw) - p - q >= H
                if best + sum(raw) - p - q != H:
                    continue
                for P, K in keep:
                    costs = [t + h for t, h in zip(P, raw, strict=True)]
                    costs[3] -= p
                    costs[4] -= q
                    hit.append([list(Z), list(K), costs, [u, v]])

    rec(m.top, (), (), 0, (m.live(m.top),))
    assert count == 2588
    return sorted(hit)


def reshape(e):
    Z, K, V = zip(*[r[:3] for r in e["route"]], strict=True)
    return [list(Z), list(K), [p - q for p, q in zip(V, (0, *V))], e["writes"]]


def addresses(s):
    z = s[0][3]
    yield z
    if u := s[3][0]:
        yield z ^ s[0][u - 1]


def chunks(x):
    return [x >> i & ((1 << 64) - 1) for i in (0, 64, 128)]


def requests(old, extra):
    A = {}

    def add(s, g, delay, a):
        Z, K, V, W = s
        t = (delay, a, sum(V), 969, *chunks(g), *Z, *K, *V, *W)
        if t not in A:
            A[t] = len(A)
        return A[t]

    cases = []
    for e in old:
        s = reshape(e)
        g = e["arrival"]
        runs = [add(s, g, t, a) for a in addresses(s) for t in (0, 1, 2)]
        runs.append(add(s, g, 3, 0))
        cases.append(runs)
    named = []
    for s in extra:
        named.append([add(s, old[1]["arrival"], 0, a) for a in addresses(s)])
        named[-1].append(add(s, old[1]["arrival"], 3, 0))
    return A, cases, named


def data(G, A):
    rows = [[len(g[2]), *chain.from_iterable(map(chunks, g[2]))] for g in G]
    rows.append(list(G[0][0]))
    assert (
        len(rows) == 5
        and len(rows[-1]) == 162
        and max(x.bit_count() for x in rows[-1]) <= 5
    )
    rows.extend([[i, *t[:-2]] for t, i in A.items()])
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def replay(m, s, g, delay, a, tokens):
    Z, K, V, W = s
    it = iter(tokens)
    # Retain the register *before* each answer, even outside the named route.
    before = []

    def visit(t, j, on, protect, reg):
        z = next(it)
        if z == -2:
            return [z, visit(t, j, on, protect, reg), visit(t, j, on, protect, reg)]
        if z == 0:
            return [0]
        k = next(it)
        day = j + 1
        before.append(reg)
        if on:
            assert (z, k) == (Z[j], K[j])
        if protect and day == 4 and a:
            mask = z
            if on and a != Z[3]:
                assert reg == W[0] and reg
                mask ^= Z[reg - 1]
            assert a == mask
        arms = [z, k]
        for u in m.fork(t, z):
            follow = on and day < 5 and g & u == g
            duty = protect and (follow or j >= delay)
            new = day if follow and day in W else reg
            arms.append(visit(u, day, follow, duty, new))
        return arms

    tree = visit(m.top, 0, True, True, 0)
    assert next(it, None) is None
    item = m.inspect(g, Z, W, tree)
    assert reshape(item) == s
    assert item["bill"]["peak"] == sum(V)
    assert item["bill"]["marks"] == sum(p[3].bit_count() for p in item["route"])
    return item["bill"], before


def dead(m, extra):
    """Eliminate second-read partitions in the relaxation forgetting all charges."""

    @cache
    def needs(g):
        if m.finished(g):
            return False
        if m.disclosed(g):
            return not all(
                m.d(g, i)
                or any(
                    all(m.d(q, i) for q in t) for x in m.masks if (t := m.fork(g, x))
                )
                for i in (0, 1)
            )
        return not any(
            all(m.finished(q) for q in t) for x in m.masks if (t := m.fork(g, x))
        )

    outside = []
    for z in (516, 768):
        for g in m.fork(m.top, z):
            if g & m.V:
                continue
            assert not m.disclosed(g)
            cuts = [q for x in m.masks if (q := m.fork(g, x))]
            good = sum(all(not needs(t) for t in q) for q in cuts)
            outside.append([z, g, m.live(g), len(cuts), good])
    inside = []
    for s in sorted({tuple(e[0][:4]) for e in extra}):
        g = m.top
        for x in s[:3]:
            q = m.fork(g, x)
            g = next(t for t in q if t & m.V)
        inside.append(
            [s, [t for t in q if t != g and not m.finished(t) and not m.fork(t, s[3])]]
        )
    return {"outside": outside, "inside": inside}


def run():
    old = read("rightsets_marks", 60)["examples"]
    m = Game()
    G, _ = source()
    assert G[0][0] == m.s
    extra = catalogue(m)
    A, cases, named = requests(old, extra)
    descriptions = {}
    for e, J in zip(old, cases, strict=True):
        for j in J:
            descriptions[j] = (reshape(e), e["arrival"])
    for s, J in zip(extra, named, strict=True):
        for j in J:
            # Distinct dates can give the same physical prices.
            descriptions.setdefault(j, (s, m.V))
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "sibling"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O1",
                "-march=native",
                str(Path(__file__).with_name("rightsets_sibling.cpp")),
                "-o",
                str(exe),
            ]
        )
        result = check_output([str(exe)], input=data(G, A), text=True)
    records = []
    for row, t in zip(result.splitlines(), A, strict=True):
        j, a, b, *r = map(int, row.split())
        assert j == len(records) and a == t[1]
        item = {
            "address": a,
            "delay": t[0],
            "states": r[:6],
            "trials": r[6:12],
            "edits": None,
        }
        if b != 999:
            policy = r[12:]
            bill, before = replay(m, *descriptions[j], t[0], a, policy)
            assert bill["edits"] == b
            item.update(edits=b, bill=bill, policy=policy, before=before)
        else:
            assert not r[12:]
        records.append(item)
    return {
        "dead": dead(m, extra),
        "controls": cases,
        "runs": records,
        "all_named": list(zip(extra, named, strict=True)),
    }


if __name__ == "__main__":
    emit(run)

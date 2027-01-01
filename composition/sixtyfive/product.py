"""Two damaged sites: retained supports, simultaneous orbit transport, square rows."""

from collections import defaultdict
from functools import cache
from itertools import combinations_with_replacement, permutations, product

from ..sixtythree.product import (
    BINARY,
    MARKED,
    SEXTICS,
    WORDS,
    U,
    V,
    match,
    partners,
    parts,
    read,
    reorder,
    second,
)
from ._write import emit


def residue_test():
    receipt = []
    for degree in (5, 4, 3):
        slots = list(parts(degree))
        pos = {x: i for i, x in enumerate(slots)}
        linked = []
        for i, x in enumerate(slots):
            line = []
            for v in V.values():
                z = tuple(3 * a + b for a, b in zip(x, v, strict=True))
                if max(z) > 32:
                    continue
                q = sum(1 << pos[u] for u, w in partners(z) if u != x)
                line.append((q, tuple((j, 32 - b) for j, b in enumerate(z) if b >= 31)))
            linked.append(sorted(line, key=lambda g: g[0].bit_count()))
        results = []
        for r in product(range(3), repeat=6):
            if (
                sum(r) != 20 - 3 * degree
                or min(r[k:5] + r[:k] + r[5:] for k in range(5)) != r
            ):
                continue
            mask = (1 << len(slots)) - 1
            rounds = 0
            while mask:
                old = mask
                for i, edges in enumerate(linked):
                    if (mask >> i) & 1 and any(
                        not (q & mask) and all(r[j] <= c for j, c in guards)
                        for q, guards in edges
                    ):
                        mask ^= 1 << i
                rounds += 1
                if mask == old:
                    break
            results.append([r, rounds, mask.bit_count()])
        receipt.append([degree, len(slots), results])
    return receipt


@cache
def normalize(r, p):
    rp = reorder(r, p)
    k = min(range(5), key=lambda j: rp[j:5] + rp[:j])
    return rp[k:5] + rp[:k] + rp[5:], p[k:5] + p[:k] + p[5:]


@cache
def maps(q):
    return [sum(((m >> i) & 1) << r for r, i in enumerate(q)) for m in range(64)]


def aligned(degree, live):
    L = list(parts(degree))
    idx = {x: i for i, x in enumerate(L)}
    rlist = [
        r
        for r in product(range(3), repeat=6)
        if sum(r) == 20 - 3 * degree and normalize(r, tuple(range(6)))[0] == r
    ]
    if degree == 5:
        rlist = live
    log = []
    rules = [[] for _ in rlist]
    for x in L:
        pair = [[] for _ in rlist]
        for v in V.values():
            z = tuple(3 * s + t for s, t in zip(x, v))
            if max(z) > 32:
                continue
            choices = [(u, match(w)) for u, w in partners(z) if u != x]
            for a, j in enumerate(rlist):
                if any(c + h > 32 for c, h in zip(z, j)):
                    continue
                row = []
                for u, p in choices:
                    h, q = normalize(j, p)
                    if h not in rlist:
                        continue
                    row.append(
                        (
                            idx[u],
                            rlist.index(h),
                            maps(q),
                            idx[reorder(u, q)],
                            idx[reorder(x, q)],
                        )
                    )
                pair[a].append(row)
        for out, seq in zip(rules, pair):
            out.append(sorted(seq, key=len))
    keys = range(len(rules))
    mm = range(32, 64)

    def create():
        return [[set() for _ in range(64)] for j in keys]

    zero = create()
    for m in mm:
        for j in keys:
            zero[j][m] = {
                i
                for i, x in enumerate(L)
                if degree == 5
                or all(t != 5 or not (m & (1 << k)) for k, t in enumerate(x))
            }
    while True:
        count = [sum(len(sets[m]) for m in mm) for sets in zero]
        log.append(count)
        if not sum(count):
            break
        nxt = create()
        for j in keys:
            for m in mm:
                s = zero[j][m]
                for i in s:
                    if all(
                        any(
                            u in s and r in zero[h][p[m]] and t in zero[h][p[m]]
                            for u, h, p, r, t in row
                        )
                        for row in rules[j][i]
                    ):
                        nxt[j][m].add(i)
        assert nxt != zero
        zero = nxt
    return [rlist, log]


def spread():
    slot = {x: i for i, x in enumerate(SEXTICS)}
    orbit = {w: min(tuple((t * j) % 33 for j in w) for t in U) for w in WORDS}
    names = defaultdict(list)
    for w in WORDS:
        names[orbit[w]].append(w)
    rows = {}
    for z in BINARY:
        a, b = read(z)
        grade = 1 if sum(z) == 37 else 2
        for p in permutations(range(6)):
            i, j = [(slot[reorder(x, p)], orbit[reorder(w, p)]) for x, w in (a, b)]
            r = tuple(32 - (3 * z[k] + grade) for k in p)
            rows.setdefault(i, set()).add((r, j))
            rows.setdefault(j, set()).add((r, i))
    forces = {}
    seed = slot[(0, 0, 0, 0, 1, 5)]
    for j, k in combinations_with_replacement(range(6), 2):
        f, v = {seed}, {orbit[MARKED]}
        while True:
            add = {
                p
                for i in f
                for l in v
                for r, p in rows.get((i, l), ())
                if r[k] > 0 and r[j] > int(j == k)
            }
            a, b = f | {i for i, _ in add}, v | {k for _, k in add}
            if a == f and b == v:
                break
            f, v = a, b
        forces[j, k] = f, v
    good = {
        k
        for k, (f, v) in forces.items()
        if len(v) == 144 and sum(5 in SEXTICS[i] for i in f) == 30
    }
    logs = []
    for (j, k), (f, v) in forces.items():
        if (j, k) in good:
            continue

        def ready(S, O, j=j, k=k):
            for i in S:
                a = SEXTICS[i]
                if 5 not in a:
                    continue
                for t in O:
                    q = match(t)
                    if q[5] != a.index(5):
                        continue
                    r = (q.index(a.index(1)) + 1) % 5
                    p = q[r:5] + q[:r] + q[5:]
                    if tuple(sorted((p.index(j), p.index(k)))) in good:
                        return True
            return False

        fm = {i for i in range(len(SEXTICS)) if not ready({i}, v)}
        vo = {o for o in names if not ready(f, {o})}

        forbid = {(i, o) for i in fm if 5 in SEXTICS[i] for o in vo if ready({i}, {o})}
        S = fm.copy()
        while True:
            old = len(S)
            for i in sorted(S):
                x = SEXTICS[i]
                ok = True
                for t in sorted(v):
                    for w in sorted(names[t]):
                        z = tuple(3 * l + y for l, y in zip(x, w))
                        if max(z) > 32 or z[k] > 31 or z[j] > 31 - int(j == k):
                            continue
                        if not any(
                            slot[u] in S
                            and orbit[ww] in vo
                            and (i, orbit[ww]) not in forbid
                            and (slot[u], orbit[ww]) not in forbid
                            for u, ww in partners(z)
                            if u != x
                        ):
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    S.remove(i)
            if old == len(S) or not f <= S:
                break
        logs.append([j, k, len(fm), len(vo), len(S)])
        assert not f <= S
        good.add((j, k))

    return [
        [*k, len(f), len(v), sum(5 in SEXTICS[i] for i in f)]
        for k, (f, v) in forces.items()
    ], logs


def run():
    r = residue_test()
    live = sorted(tuple(v) for _, _, t in r for v, n, m in t if m)
    assert live == [(0, 0, 2, 2, 1, 0), (0, 2, 1, 1, 1, 0), (1, 1, 1, 1, 1, 0)]
    five = aligned(5, live)
    six = aligned(6, None)
    a, b = spread()
    assert len(b) == 7
    z = (5, 20, 14, 23, 26, 29)
    assert [
        x for x, w in partners(z) if x == (1,) * 6 or (not x[0] and min(x[1:]) == 1)
    ] == [(0, 2, 1, 1, 1, 1)]
    return {
        "residues": r,
        "five": five,
        "six": six,
        "forced": a,
        "damaged": b,
        "last": z,
        "square": second(),
    }


if __name__ == "__main__":
    emit(run)

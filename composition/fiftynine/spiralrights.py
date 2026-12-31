"""Damaged Boolean windows, and exact affine saturation on a repeated service."""

from functools import cache
from itertools import combinations
from time import process_time

from ..fiftyseven.rightsets import read
from ..fiftysix.reserved import dominates, prune, trips


def windows():
    cat = read("beforerate")["questions"]["joint"]["catalogue"]
    return [q for _, q in cat], [v[2] for v, _ in cat]


def tables(tab, physical, halves, stock, lie, mixed=False):
    """Reply 1, reply 0, announced silence. Tree includes every reachable process."""

    def weight(c, s, n):
        return c.bit_count() * (1 + lie * n) + s.bit_count()

    @cache
    def branch(c, s, n, allowed):
        if (c | s).bit_count() <= 1:
            return (c | s).bit_length() - 1
        if n == 0:
            return None
        queue = []
        for j in allowed:
            z = tab[j]
            kids = [(c & x, (s & x) | (c & ~x if lie else 0)) for x in (z, 65535 ^ z)]
            if (not lie or mixed) and c:
                kids.append((0, c))
            w = max(weight(a, b, n - 1) for a, b in kids)
            if w <= 2 ** (n - 1):
                queue.append((w, j, kids))
        for _, j, kids in sorted(queue):
            usable = tuple(i for i in allowed if physical[i] != physical[j])
            answer = []
            for a, b in kids:
                t = branch(a, b, n - 1, usable)
                if t is None:
                    break
                answer.append(t)
            else:
                return [j, *answer]

    return [branch(h, 0, 6 if lie else 4, stock) for h in halves]


def settle(A, candidate):
    if any(dominates(y, candidate) for y in A):
        return
    A[:] = [y for y in A if not dominates(candidate, y)]
    A.append(candidate)


def affine(req, S, kind, priced=False, step=2):
    branches = trips(S, kind, 2, 1)

    def mask(x):
        return sum(1 << j for j in set(x))

    def entry(x, U):
        return (
            (78 if priced else 1) * (1 + 2 * bool(U & 4) + 3 * bool(U & 8)),
            0,
            sum(a != b for a, b in zip(x, (2, 3, req), strict=True)),
            0,
        ) + ((0,) if priced else ())

    def start(x, y):
        return sum(a != b == 4 for a, b in zip(x, y, strict=True))

    def plus(row, b, moves=0):
        a, p, *extra = row
        return (a + moves * priced, p + b, *extra)

    def count(x, y):
        return sum(a != b for a, b in zip(x, y, strict=True))

    roots = [(x, mask(x)) for x in branches]
    out = {}
    todo = list(roots)
    while todo:
        key = todo.pop()
        if key in out:
            continue
        x, U = key
        edges = []
        for r, t, z in branches[x]:
            nxt = z, U | mask(t) | mask(z)
            todo.append(nxt)
            edges.append(
                (
                    nxt,
                    plus(entry(r, U | mask(r)), start(x, r), count(x, r)),
                    start(x, t) + start(t, z),
                    count(x, t) + count(t, z),
                )
            )
        out[key] = edges

    def iterate(previous):
        result = {}
        for key, edges in out.items():
            val = entry(*key)
            G = []
            for nxt, alt, fee, moved in edges:
                for p in previous[nxt]:
                    settle(G, prune(val, alt, *(plus(x, fee, moved) for x in p)))
            result[key] = tuple(sorted(G))
        return result

    def stage(previous):
        G = []
        for key in roots:
            for p in previous[key]:
                settle(G, prune(*(plus(x, int(4 in key[0])) for x in p)))
        return tuple(sorted(G))

    def lift(x, y):
        if len(x) != len(y):
            return None
        a = []
        for p, q in zip(x, y, strict=True):
            if len(p) != len(q):
                return None
            b = []
            for (r, u, t, *_), (s, v, w, *_) in zip(p, q, strict=True):
                if t != w or v < u or r > s or (not priced and r != s):
                    return None
                b.append((r, u, t, v - u) + ((s - r,) if priced else ()))
            a.append(tuple(b))
        return tuple(a)

    def advanced(x):
        return tuple(
            sorted(
                tuple(sorted(plus(row, row[3], row[4] if priced else 0) for row in p))
                for p in x
            )
        )

    history = [{key: ((entry(*key),),) for key in out}]
    for k in range(1, 17):
        history.append(iterate(history[-1]))
        if k < step + 1:
            continue
        cand = {key: lift(history[k - step][key], history[k][key]) for key in out}
        if None in cand.values():
            continue
        symbolic = [cand]
        for _ in range(step):
            symbolic.append(iterate(symbolic[-1]))
        if not all(symbolic[-1][key] == advanced(cand[key]) for key in out):
            continue
        return {
            "starts": k - step,
            "states": len(out),
            "initial": [stage(s) for s in history[1 : k - step]],
            "periodic": [stage(s) for s in symbolic[:-1]],
        }
    if priced:
        return {
            "starts": None,
            "states": len(out),
            "initial": [stage(s) for s in history[1:]],
            "periodic": [],
        }
    raise ValueError([req, kind, "no slope"])


def faces(priced=False):
    return {
        f"{req}/{kind}": affine(req, s, kind, priced)
        for req, s in ((2, (0, 1)), (3, (1, 2)))
        for kind in ("busy", "first")
    }


def conclude():
    tab, s = windows()
    assert tab[78] == 50300
    halves = (tab[78], 65535 ^ tab[78])
    active = [j for j in range(len(tab)) if s[j] != s[78]]
    balanced = [[j for j in active if (tab[j] & h).bit_count() == 4] for h in halves]
    assert not set(balanced[0]) & set(balanced[1])
    dual = {
        (0, 8): 2,
        (0, 11): 2,
        (1, 9): 1,
        (1, 11): 3,
        (2, 4): 2,
        (2, 5): 2,
        (2, 15): 4,
        (3, 10): 6,
        (4, 5): 1,
        (4, 15): 5,
        (5, 14): 4,
        (5, 15): 1,
        (6, 14): 6,
        (8, 11): 6,
        (9, 11): 1,
        (10, 14): 12,
    }
    pairs = [
        (i, j)
        for i, j in combinations(range(16), 2)
        if ((tab[78] >> i ^ tab[78] >> j) & 1) == 0
    ]
    assert set(dual) <= set(pairs) and sum(dual.values()) == 58
    weights = [dual.get(k, 0) for k in pairs] + [6, 0]

    def incidence(j):
        q = tab[j]
        b = [(q >> i ^ q >> k) & 1 for i, k in pairs] + [int(j in B) for B in balanced]
        return sum(1 << l for l, x in enumerate(b) if x), 20 - sum(
            x * y for x, y in zip(b, weights, strict=True)
        )

    raw = {j: incidence(j) for j in active}
    assert min(y for x, y in raw.values()) == 0
    order = sorted(active, key=lambda j: (raw[j][1], -raw[j][0].bit_count()))
    cuts = [
        sum(1 << t for t, i in enumerate(order) if raw[i][0] >> j & 1)
        for j in range(58)
    ]
    reached = [0] * 8
    covered = []

    def bits(v):
        while v:
            yield (v & -v).bit_length() - 1
            v &= v - 1

    def search(a, b, bank, k, slack, selected):
        reached[k] += 1
        if not b:
            assert k == 0
            verdict = tables(tab, s, halves, tuple(sorted(selected)), False)
            assert None in verdict
            covered.append([sorted(selected), [q is not None for q in verdict]])
            return
        if not k or k < 2 and a:
            return
        if k <= 2:
            for j in bits(a if k == 2 else b):
                bank &= cuts[j]
                if not bank:
                    return
        choices = min((bank & cuts[j] for j in bits(a or b)), key=int.bit_count)
        if choices.bit_count() < (2 if a else 1):
            return
        for t in bits(choices):
            bank ^= 1 << t
            i = order[t]
            z, d = raw[i]
            if d > slack:
                break
            room = slack - d - sum(weights[l] for l in bits(z & ~b))
            if room >= 0:
                search(a & ~z, (b & ~z) | a, bank, k - 1, room, (*selected, i))

    init = (1 << 58) - 1
    search(init, init, (1 << len(active)) - 1, 7, 7 * 20 - 2 * sum(weights), ())
    assert len(covered) == 61
    claim = []
    for menu, lie in (
        ((60, 131, 9, 4, 127, 62, 7, 100), False),
        ((131, 61, 4, 60, 8, 132, 93, 7, 127, 6), True),
    ):
        assert len(set(menu)) == len(menu) and set(menu) <= set(active)
        t = tables(tab, s, halves, menu, lie, lie)
        assert None not in t
        claim.append([menu, t])
    return {
        "balanced": balanced,
        "weights": sorted(dual.items()),
        "visited": reached,
        "seven": covered,
        "witness": claim,
    }


def run(times, inputs):
    t = process_time()
    table = faces()
    times["faces"] = process_time() - t
    t = process_time()
    claim = conclude()
    times["windows"] = process_time() - t
    return {"faces": table, "priced": faces(True), "windows": claim}

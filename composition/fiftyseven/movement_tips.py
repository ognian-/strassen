"""One-error rooted-triple stocks at bounded feedback depth."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyfive.repairreads import JOINT, indices, reduced
from ..fiftysix import batchtriples as bt


def tables():
    _tips, tests, raw = reduced()
    assert len(tests) == 1669
    arcs = {}
    by = {}
    for i, r in sorted(raw):
        for v in [r] + [r ^ (1 << j) for j in indices(JOINT)]:
            by.setdefault(v, set()).add(i)
    for a, b in combinations(sorted(raw), 2):
        n = (a[1] ^ b[1]).bit_count()
        if a[0] == b[0] or n > 2:
            continue
        for x in raw[a]:
            for y in raw[b]:
                k = x ^ y
                arcs[k] = max(arcs.get(k, 0), 3 - n)
    assert len(arcs) == 26395
    return tests, raw, arcs, sorted(v for v, y in by.items() if len(y) > 1)


from .movement import read

STOCK = (
    629,
    1419,
    296,
    460,
    487,
    764,
    777,
    813,
    894,
    1061,
    1137,
    1223,
    1242,
    1325,
    1341,
    1423,
    1425,
    652,
    1424,
)


def stock(T, tbl, arcs, ids, S):
    assert len(tbl) == 492 and sum(map(len, tbl.values())) == 4214 and len(ids) == 650
    assert len(S) == len(set(S))
    payment = bt.blind(arcs)
    q = sum(1 << j for j in S)
    assert all((m & q).bit_count() >= d for m, d in arcs.items())
    tight = {
        j: next(
            (
                hex(m)
                for m, d in arcs.items()
                if m >> j & 1 and (m & q).bit_count() == d
            ),
            None,
        )
        for j in S
    }
    assert all(tight.values())
    menus = {}
    counts = Counter()
    lengths = Counter()
    obligations = Counter()
    programs = []
    charge = 0
    for v in ids:
        options = bt.options(v, tbl)
        p, k = bt.adaptive(options, S, 5)
        charge += k
        assert p is not None
        keys, h = bt.replay(options, p)
        assert h[-1][0] <= 5
        lengths[h[-1][0]] += 1
        counts.update(dict(h))
        obligations[p[0]] += 1
        menus[v] = sum(1 << j for j in keys)
        programs.append([v, p])
    renewal = Counter()
    for a, b in combinations(menus.values(), 2):
        renewal[(a & ~b).bit_count()] += 1
        renewal[(b & ~a).bit_count()] += 1
    assert sum(renewal.values()) == 650 * 649
    return {
        "order": S,
        "positions": [[j, *[a.bit_length() - 1 for a in T[j]]] for j in S],
        "lower": payment["lower"],
        "private": tight,
        "branches": charge,
        "programs": programs,
        "replies": sorted(counts.items()),
        "depths": sorted(lengths.items()),
        "roots": sorted(obligations.items()),
        "new_keys": sorted(renewal.items()),
    }


def join(x, y):
    a = tuple(u & v or u | v for u, v in zip(x[0], y[0], strict=True))
    return a, x[1] + y[1] + sum(not u & v for u, v in zip(x[0], y[0], strict=True))


def catalogs(words):
    @cache
    def rooted(m):
        if not m & (m - 1):
            return [(tuple(map(int, words[m.bit_length() - 1])), 0)]
        result = []
        a = (m - 1) & m
        while a:
            if a & (m & -m):
                for x in rooted(a):
                    for y in rooted(m ^ a):
                        result.append(join(x, y))
            a = (a - 1) & m
        return result

    return rooted


def symbol():
    # Keep every named topology, including duplicate profiles.
    t = read("boundarydraws", 55)[0]
    W = t["words"][:9]
    assert len(W) == 9 and all(len(w) == 6 for w in W)

    def candidate(old, new, x, idx):
        # One-unit Lipschitz bound for one changed leaf at one site.
        initial = [join(x, q)[1] for q in old]
        finals = [join(x, q)[1] for q in new]
        assert max(abs(u - v) for u, v in zip(initial, finals, strict=True)) <= idx
        low = min(initial)
        best = min(finals)
        assert low - idx <= best <= low + idx

        def tied(profiles, costs, v):
            return Counter(p[0] for p, c in zip(profiles, costs, strict=True) if c == v)

        O = tied(old, initial, low)
        F = tied(new, finals, best)
        # Inspect buckets in nondecreasing old score. Stop strictly
        # past best+idx, since equal candidates must all be returned.
        bound = low + idx
        rows = []
        for i in sorted(range(len(initial)), key=initial.__getitem__):
            if initial[i] > bound + idx:
                break
            bound = min(bound, finals[i])
            rows.append(i)
        found = Counter(new[i][0] for i in rows if finals[i] == bound)
        assert bound == best and found == F
        return [
            idx,
            len(new),
            len(rows),
            int(O != F or low != best),
            len(F),
            sum(F.values()),
        ]

    initial = catalogs(W)
    answers = []
    for step, (tip, j) in enumerate(((0, 0), (1, 1)), 1):
        a = W.copy()
        q = a[tip]
        a[tip] = q[:j] + str(3 - int(q[j])) + q[j + 1 :]
        changed = catalogs(a)
        report = []
        for mask in range(512):
            if mask & 3 != 3 or mask.bit_count() != 5:
                continue
            R = initial(mask)
            S = changed(mask)
            left = initial(511 ^ mask)
            assert len(R) == len(S) == 105 and len(left) == 15
            for x in left:
                report.append(candidate(R, S, x, step))
        assert len(report) == 525
        totals = [sum(t[i] for t in report) for i in range(1, 6)]
        answers.append(
            {
                "tip": tip,
                "column": j,
                "queries": len(report),
                "totals": totals,
                "probes": sorted(Counter(t[2] for t in report).items()),
            }
        )

        W = a
    return {"case": t["key"], "steps": answers}


def run(times, inputs):
    panel = stock(*tables(), STOCK)
    return {"stock": panel, "filter": symbol()}


def neighbors(tests, tbl, arcs, ids):
    """Can any stock retaining at least sixteen positions save one address?"""
    from itertools import chain

    S = STOCK
    support = sum(1 << j for j in S)
    outside = ((1 << len(tests)) - 1) ^ support
    relevant = [
        (a, b, a & support)
        for a, b in arcs.items()
        if (a & support).bit_count() <= b + 2
    ]
    enters = {k: [] for k in S}
    for i, (_, _, m) in enumerate(relevant):
        for j in indices(m):
            enters[j].append(i)

    def complements(removed):
        kept = support ^ sum(1 << j for j in removed)
        size = len(removed) - 1
        allowed = outside
        single = []
        for i in set(chain.from_iterable(enters[j] for j in removed)):
            a, b, m = relevant[i]
            n = b - (m & kept).bit_count()
            if n > size:
                return
            if n and n == size:
                allowed &= a
            elif n > 0:
                single.append(a)
            if not allowed:
                return
        if not size:
            yield kept
        elif size == 1:
            for j in indices(allowed):
                yield kept | 1 << j
        else:
            first = (
                min([allowed, *single], key=lambda t: (t & allowed).bit_count())
                & allowed
            )
            for j in indices(first):
                second = allowed ^ (1 << j)
                for a in single:
                    if not (a >> j & 1):
                        second &= a
                        if not second:
                            break
                for k in indices(second):
                    if j < k or not (first >> k & 1):
                        yield kept | 1 << j | 1 << k

    challenge = 4294983684
    assert challenge in ids
    V = bt.options(challenge, tbl)

    @cache
    def column(j):
        a = sum((w >> j & 1) << i for i, (_, w, _) in enumerate(V))
        return min(a, a ^ ((1 << len(V)) - 1))

    totals = []
    for d in (1, 2, 3):
        m = work = 0
        tried = set()
        for gone in combinations(S, d):
            for q in complements(gone):
                assert q.bit_count() == 18
                m += 1
                keys = list(indices(q))
                code = tuple(sorted(map(column, keys)))
                if code in tried:
                    continue
                tried.add(code)
                answer, n = bt.adaptive(V, keys, 5)
                assert answer is None
                work += n
        totals.append([d, m, len(tried), work])
    return totals


if __name__ == "__main__":
    print(neighbors(*tables()))

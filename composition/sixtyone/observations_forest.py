"""One response to the damaged transcript and the first reliable wave."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations as choose
from itertools import permutations

from ..sixty.observations_forest import E, F, N, P, can_hide, crossing, produce, tests
from .observations import emit

CYCLE = (*zip(range(5), range(1, 6)), (0, 5))


def relabel(p, items):
    return tuple(sorted(p[i] for i in items))


def equal():
    # A nonempty signed set of differences, at equal base and singletons.
    cases = Counter()
    for k in range(1, 7):
        for edges in choose(CYCLE, k):
            for m in range(1 << (k - 1)):
                pos = {e for j, e in enumerate(edges) if m >> j & 1}
                h = sum(
                    len({e in pos for e in edges if set(e) <= set(q)}) == 1 for q in F
                )
                cases[k, h] += 1
                if h <= 2:
                    assert edges == CYCLE and m == 21
    types = []
    for a in P:
        if not all(a[i] == a[j] for i, j in CYCLE[::2]):
            continue
        for b in P:
            if all(b[i] == b[j] for i, j in CYCLE[1::2]) and all(
                (a[i] == a[j]) == (b[i] == b[j]) for i, j in E if (i, j) not in CYCLE
            ):
                types.append([a, b])
    assert len(types) == 1
    return {"counts": [[*k, v] for k, v in sorted(cases.items())], "types": types}


@cache
def survivors(f, spec):
    V = set(N) - {spec}
    ans = []
    for size in (1, 2):
        for bad in choose([*((i,) for i in V), *choose(V, 2)], size):
            hit = [
                sum(set(y) <= V - set(x) for y in bad)
                for x in choose(V, 2)
                if x not in f
            ]
            if 0 not in hit or 1 not in hit:
                assert 1 in hit and size == 2 and len(bad[0]) == 1
                if len(bad[1]) == 2:
                    u = bad[0][0]
                    assert all(tuple(sorted((u, j))) in f for j in bad[1])
                affected = frozenset(
                    tuple(sorted((V - set(t)) | ({spec} if len(t) == 2 else set())))
                    for t in bad
                )
                ans.append(affected)
    return ans


def possible(f, S, e, a, b, v):
    # Return a superset of possible individual damaged four-set locations.
    for i in N:
        if a.count(a[i]) == b.count(b[i]) == 1 and v[i] == 0:
            opts = survivors(f, i)
            if not any(S <= X and all(u in X or w in X for u, w in e) for X in opts):
                return set()
    if not e or len(S) == 2:
        return set(S) if len(S) == 2 else set(F)
    return {
        z
        for X in choose(F, 2)
        if S <= set(X) and all(u in X or w in X for u, w in e)
        for z in X
    }


def signedconf(C, low):
    rows = []
    for k in (4, 5):
        for bad in choose(N, 6 - k):
            perm = tuple(x for x in N if x not in bad) + bad
            p = list(map(perm.index, N))
            f = tuple(sorted(relabel(p, ij) for ij in C))
            for a, b, v, s in produce(k, low, f):
                S, e, _ = tests(k, low, f, a, b, v)
                if len(S) > 2 or not can_hide(S, e):
                    continue
                if (
                    not low
                    and k == 5
                    and any(a.count(a[i]) == b.count(b[i]) == 1 for i in range(5))
                ):
                    continue
                q = possible(f, S, e, a, b, v)
                if not q:
                    continue
                rows.append(
                    (
                        tuple(a[i] for i in p),
                        tuple(b[i] for i in p),
                        bad,
                        {relabel(perm, w) for w in q},
                    )
                )
    return rows


def show(hidden):
    C = CYCLE[:-1] if hidden else CYCLE
    edges = defaultdict(set)
    first = defaultdict(set)
    counts = []
    for m in [-1, 0, 1, 2] if hidden else [-1, 5]:
        X = [x for j, x in enumerate(C) if j != m]
        R = signedconf(X, False)
        t = len(R)
        if hidden:
            R += signedconf(X, True)
        counts.append([m, t, len(R) - t])
        for a, b, bad, q in R:
            for x, y in (
                permutations(bad)
                if len(bad) == 2
                else ((bad[0], bad[0]), (6, bad[0]), (bad[0], 6))
            ):
                for k in range(2 if hidden else 6):
                    p = [(5 - j if k else j) if hidden else (j - k) % 6 for j in N]

                    def rev(A, i, p=p):
                        K = [A[p.index(j)] for j in N]
                        return tuple(K.index(v) for v in K), 6 if i == 6 else p[i]

                    A, B = rev(a, x), rev(b, y)
                    c = -1 if m < 0 else C.index(relabel(p, C[m]))
                    if m < 0:
                        first[k, A, B].update(relabel(p, w) for w in q)
                        first[k, B, A].update(relabel(p, w) for w in q)
                    edges[A, B].add(c)
                    edges[B, A].add(c)
    damage = {
        (a, b): set.intersection(*(first[k, a, b] for k in range(2 if hidden else 6)))
        for a, b in edges
    }
    by = defaultdict(set)
    for a, b in edges:
        by[a].add(b)
    out = Counter()
    escapes = []

    def rec(A, B, u):
        out[len(A), len(u)] += 1
        if len(u) == len(C):
            forced = []
            for x in A:
                T = [damage[x, y] for y in A if x != y and damage[x, y]]
                if T and not set.intersection(*T):
                    forced.append([x, [[y, sorted(damage[x, y])] for y in A if y != x]])
            assert forced
            escapes.append([A, forced])
            return
        B = B.copy()
        for b in sorted(B):
            B.remove(b)
            v = u.union(*(edges[a, b] - {-1} for a in [*A, b]))
            rec(A + [b], B & by[b], v)

    rec([], set(by), set())
    return {
        "initial": sorted(set(E) - set(C)),
        "optional": C,
        "counts": counts,
        "cliques": [[*k, v] for k, v in sorted(out.items())],
        "escapes": escapes,
    }


def control():
    data = crossing()
    # Hide the wedge 01,05 among cycle edges. Same pair is 12,23 on the path.
    received = []
    for p in ([0, 2, 3, 4, 1, 5], [2, 0, 4, 5, 1, 3]):
        changed = []
        for t in data["delta"]:
            changed.append([[relabel(p, w), a, b] for w, a, b in t])
        assert all(w in CYCLE for w, a, b in changed[1])
        old, new = (r[0] for r in changed[1])
        received.append(
            {"pair": [old, new], "raw": [[t[0][:2], t[1][::2]] for t in changed[::2]]}
        )
    return {"instrument": data, "transcripts": received}


def run():
    return {
        "control": control(),
        "equal": equal(),
        "fixed": show(False),
        "hidden": show(True),
    }


if __name__ == "__main__":
    emit(run)

"""A mask function attaining the time-dependent lower bound at both dates."""

from collections import Counter

from ._lights import Lights

CORE = dict(zip("bdehkmnjg", [1, 2, 4, 8, 16, 32, 8, 32, 32], strict=True))


def reduce_word(s):
    z = s.replace("f", "")
    return z.replace("k", "").replace("o", "") if "o" in z else z


def assign(g, A):
    # The 34 fixed words cover both seeds on the paths requiring a question.
    fixed = {s: sum(CORE[j] for j in s) for s in A if set(s) <= CORE.keys()}
    fixed["hmn"] = 32
    assert len(set(fixed.values())) == len(fixed) == 34
    free = sorted(A - fixed.keys(), key=lambda x: (len(x), x))
    assert free[:8] == ["a", "ab", "ad", "ae", "ah", "ak", "ei", "el"]
    V = sorted(set(range(64)) - set(fixed.values()), key=lambda x: (x.bit_count(), x))
    H = {j: set() for j in free}
    for G in g.H[1:]:
        for s, w, x in G:
            t = g.seed[s]
            arc = [""]
            for i in w:
                t = g.next[t][i]
                arc.append(reduce_word(g.word(t)))
            assert t == x
            if arc[-1] in H:
                H[arc[-1]].add(tuple(arc))
            else:
                assert all(y in fixed for y in arc)
    # Each nonterminal word has its own variable. The remaining 21 affect
    # only their own endings, allowing exact Hall pruning and assignment.
    assert all(
        not set(arc[:-1]).intersection(free[8:]) for B in H.values() for arc in B
    )
    D = fixed.copy()
    history = []

    def visit(limit, T, used):
        T[len(used)] += 1
        L = {}
        for y in free:
            if y in D:
                continue
            checks = []
            for arc in H[y]:
                cost = 0
                a = D[""]
                for j in arc[1:]:
                    if j == y:
                        checks.append((a, limit - cost))
                        break
                    if j not in D:
                        break
                    b = D[j]
                    cost += (a ^ b).bit_count()
                    a = b
            L[y] = [
                v
                for v in V
                if v not in used and all((v ^ u).bit_count() <= B for u, B in checks)
            ]
            if not L[y]:
                return
        match = {}

        def add(y, seen):
            for v in L[y]:
                if v in seen:
                    continue
                seen.add(v)
                if v not in match or add(match[v], seen):
                    match[v] = y
                    return True
            return False

        if not all(add(y, set()) for y in L):
            return
        if len(used) == 8:
            return {**D, **{y: v for v, y in match.items()}}
        j = (
            min((h for h in free[:8] if h not in D), key=lambda h: len(L[h]))
            if used
            else "a"
        )
        for v in L[j]:
            D[j] = v
            R = visit(limit, T, used | {v})
            del D[j]
            if R:
                return R

    for limit in (5, 6):
        T = Counter()
        codes = visit(limit, T, set())
        history.append([limit, sorted(T.items()), bool(codes)])
        if codes:
            break
    assert history[0][-1] is False and codes
    return codes, history


def compute(g, codes):
    (sink,) = set(range(64)) - set(codes.values())

    def cls(x):
        s = reduce_word(g.word(x))
        return s if s in codes else s.replace("k", "")

    C = {x: codes.get(cls(x), sink) for x in g.nodes}
    table = {}
    for x, i, y in g.edges:
        assert table.setdefault((C[x], i), C[y]) == C[y]
    return C, table, sink


def run(times, inputs):
    g = Lights()
    A = {reduce_word(g.word(x)) for B in g.dates for x in B}
    assert len(A) == 63
    codes, history = assign(g, A)
    C, T, sink = compute(g, codes)
    Q = g.buy([0, 0], 6, lambda r, i: T[r, i], 3)
    assert Q["graph"][-1] == [(1, len(g.nodes))]
    assert [r[4][2] for r in Q["dates"]] == [9, 10, 11]
    assert max(r[4][0] for r in Q["dates"]) == 6
    # Test the raw, unordered action formula on every permitted prefix, and
    # all continuations into the common sink.
    assert all(v == sink for (r, i), v in T.items() if r == sink)
    classes = {}
    for B in g.dates:
        for x in B:
            S = reduce_word(g.word(x))
            assert classes.setdefault((x.bit_count(), S), g.word(x)) == g.word(x)
    return {
        "codes": dict(sorted(codes.items())),
        "bounds": history,
        "spare": sink,
        "occupied": sorted(Counter(C.values()).items()),
        "table": sorted([*p, v] for p, v in T.items()),
        "certificate": Q,
    }

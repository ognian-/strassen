"""Rooted triples and clades on the held five topologies."""

from functools import cache
from itertools import combinations

from .common import old, past

FOREST = tuple(frozenset(r[1]) for r in past(44, "pins")["trees"][-1])
MASK = max(FOREST[0], key=int.bit_count)
LEAVES = [1 << i for i in range(MASK.bit_length()) if MASK >> i & 1]
BANK = [
    tuple(sorted(q[:2])) + (q[2],) if isinstance(q, list) else q
    for q in old("cohorts")["phylo"]["chosen"]
]


def exchange(t, a, b):
    return t ^ (a | b) if bool(a & t) != bool(b & t) else t


@cache
def lca(i, a, b):
    return min((v for v in FOREST[i] if v & a and v & b), key=int.bit_count)


def edited(edit):
    i, a, b = edit
    return frozenset(exchange(t, a, b) for t in FOREST[i])


def answer(E, q):
    i, a, b = E
    if isinstance(q, int):
        return exchange(q, a, b) in FOREST[i]
    x, y, z = (exchange(v, a, b) for v in q)
    return not lca(i, x, y) & z


def profile(E, bank):
    return sum(int(answer(E, q)) << i for i, q in enumerate(bank))


def pairs():
    base = [profile((i, 0, 0), BANK) for i in range(len(FOREST))]
    for i, j in combinations(range(len(FOREST)), 2):
        yield (i, 0, 0), j, (base[i] ^ base[j]).bit_count()
    for i in range(len(FOREST)):
        for a, b in combinations(LEAVES, 2):
            E = i, a, b
            if edited(E) in FOREST:
                continue
            u = profile(E, BANK)
            for j in range(len(FOREST)):
                if i != j:
                    yield E, j, (u ^ base[j]).bit_count()


def families():
    import numpy as np

    # Label clades by their actual masks and triples by leaf indices.
    S = set(BANK)
    Q = [v for v in sorted(set().union(*FOREST)) if v not in S]
    idx = {v: i for i, v in enumerate(LEAVES)}
    h = len(LEAVES)
    TS = np.array(
        [
            (a, b, c)
            for a, b in combinations(range(h), 2)
            for c in range(h)
            if c != a and c != b and (LEAVES[a], LEAVES[b], LEAVES[c]) not in S
        ],
        dtype=np.int16,
    ).T
    A, B, C = TS
    truth = np.zeros((len(FOREST), h, h, h), dtype=bool)
    for i in range(len(FOREST)):
        for j, k in combinations(range(h), 2):
            u = lca(i, LEAVES[j], LEAVES[k])
            truth[i, j, k] = truth[i, k, j] = [not w & u for w in LEAVES]
    ref = [truth[i, A, B, C] for i in range(len(FOREST))]
    data = [(E, j, 3 - d) for E, j, d in pairs() if d < 3]
    clades = {z for E, j, k in data for z in edited(E) ^ FOREST[j]} - S - set(Q)
    Q = Q + sorted(clades)
    lut = {v: i for i, v in enumerate(Q)}

    def feature(i):
        if i < len(Q):
            return Q[i]
        return tuple(LEAVES[t] for t in TS[:, i - len(Q)])

    @cache
    def support(k):
        key = feature(k)
        a = np.array([answer(E, key) != answer((j, 0, 0), key) for E, j, d in data])
        return a

    @cache
    def row(k):
        E, j, _ = data[k]
        i, a, b = E
        v = np.zeros(len(Q) + len(A), dtype=bool)
        for t in edited(E) ^ FOREST[j]:
            if t not in S:
                v[lut[t]] = True
        if a:
            r = np.arange(h)
            u, w = idx[a], idx[b]
            r[u], r[w] = w, u
            t = truth[i, r[A], r[B], r[C]]
        else:
            t = ref[i]
        v[len(Q) :] = t ^ ref[j]
        return v

    return data, len(Q), len(A), feature, row, support


def project(data, n, feature, row, support, verbose=False):
    """Refine the finite measurement classes on violated training rows."""

    import highspy as hi
    import numpy as np

    labels = np.zeros(n, dtype=np.int32)
    cells = []
    goal = np.array([d for E, j, d in data], dtype=np.int16)
    kept = []
    log = []
    while True:
        error = goal - sum(map(support, kept))
        if error.max() <= 0:
            break
        # A hard failing comparison for each ordered pair of tree names.
        groups = {}
        for i in np.flatnonzero(error):
            if error[i] > 0:
                E, j, _k = data[i]
                q = (E[0], j)
                groups[q] = max(groups.get(q, (0, 0)), (int(error[i]), -i))
        pick = [-i for _, i in sorted(groups.values(), reverse=True)[:12]]
        for i in pick:
            _, labels = np.unique(2 * labels + row(i), return_inverse=True)
            labels = labels.astype(np.int32)
        cells.extend(pick)
        _u, I, counts = np.unique(labels, return_index=True, return_counts=True)
        M = np.array([row(i)[I] for i in cells])
        h = hi.Highs()
        h.silent()
        h.setOptionValue("threads", 1)
        h.setOptionValue("mip_rel_gap", 0.0)
        V = h.addVariables(
            len(I),
            lb=0,
            ub=list(np.minimum(counts, 3).astype(float)),
            type=hi.HighsVarType.kInteger,
        )
        for i, A in zip(cells, M):
            h.addConstr(h.qsum(V[int(t)] for t in np.flatnonzero(A)) >= data[i][-1])
        h.minimize(h.qsum(V))
        assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
        kept = []
        for t, v in enumerate(V):
            r = round(h.val(v))
            if r:
                kept.extend(map(int, np.flatnonzero(labels == t)[:r]))
        assert len(kept) == round(h.getInfo().mip_dual_bound)
        log.append([len(cells), len(I), len(kept), int((error > 0).sum())])
        if verbose:
            print(log[-1], len(row(0)), flush=True)
        for i in cells:
            assert sum(row(i)[t] for t in kept) >= data[i][-1]
        assert len(kept) <= 7
    return [log, [data[i] for i in cells], [feature(t) for t in kept]]


def fit():
    """Discover the extra rows from the leaf swaps alone, without scoring NNI."""
    import numpy as np
    from scipy.optimize import linprog

    data, n, m, feature, row, support = families()
    log, hard, repair = project(data, n + m, feature, row, support)
    I = [data.index(t) for t in hard]
    labels = np.zeros(n + m, dtype=np.int32)
    for k in I:
        _, labels = np.unique(2 * labels + row(k), return_inverse=True)
        labels = labels.astype(np.int32)
    _, U = np.unique(labels, return_index=True)
    M = np.array([row(i)[U] for i in I], dtype=int)
    d = np.array([data[i][-1] for i in I])
    lp = linprog(-d, A_ub=M.T, b_ub=np.ones(len(U)), bounds=[(0, None)] * len(I))
    for k in range(1, 100000):
        z = np.rint(lp.x * k).astype(int)
        if int(d @ z) > (len(repair) - 1) * max(M.T @ z):
            return {
                "repair": repair,
                "stages": log,
                "dual": [[t, int(y)] for t, y in zip(hard, z) if y],
            }
    raise ValueError("No rounded integer lower bound")


if __name__ == "__main__":
    import json

    print(json.dumps(fit(), indent=2))

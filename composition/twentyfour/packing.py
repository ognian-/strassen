"""Two restorations after four chart losses with and without early commitment."""

import json
from collections import Counter, deque
from functools import cache
from itertools import combinations
from time import perf_counter

from ..campaign23 import ARCHIVE
from ..twentythree.rdic import Pricing
from .jets import val


def determinant(rows):
    a = [list(r) for r in rows]
    d = sign = 1
    for i in range(len(a) - 1):
        j = next((k for k in range(i, len(a)) if a[k][i]), None)
        if j is None:
            return 0
        if i != j:
            a[i], a[j] = a[j], a[i]
            sign *= -1
        for r in range(i + 1, len(a)):
            for h in range(i + 1, len(a)):
                a[r][h], u = divmod(a[r][h] * a[i][i] - a[i][h] * a[r][i], d)
                assert u == 0
        d = a[i][i]
    return sign * a[-1][-1] if a else 1


def echelon(rows, p, ids):
    basis = {}
    independent = []
    for i in ids:
        v = [x % p for x in rows[i]]
        for k, r in sorted(basis.items()):
            if v[k]:
                v = [(a - v[k] * b) % p for a, b in zip(v, r)]
        if any(v):
            k = next(j for j, x in enumerate(v) if x)
            inv = pow(v[k], -1, p)
            basis[k] = [x * inv % p for x in v]
            independent.append(i)
    return independent, sorted(basis)


def shared(rows):
    """Grow a common independent set and certify the final rank-sum cut."""
    E = set(range(len(rows)))
    common_set = set()

    def rank(p, S):
        return len(echelon(rows, p, sorted(S))[0])

    # Compute each single replacement against the reduced row coefficients.
    def exchanges(p):
        basis = {}
        for i in sorted(common_set):
            v = [x % p for x in rows[i]]
            a = [int(j == i) for j in range(len(rows))]
            for k, (b, y) in sorted(basis.items()):
                if v[k]:
                    a = [(t - v[k] * s) % p for t, s in zip(a, y)]
                    v = [(t - v[k] * s) % p for t, s in zip(v, b)]
            k = next(j for j, x in enumerate(v) if x)
            inv = pow(v[k], -1, p)
            basis[k] = ([x * inv % p for x in v], [x * inv % p for x in a])
        add = set()
        arcs = {}
        for i in E - common_set:
            v = [x % p for x in rows[i]]
            a = [0] * len(rows)
            for k, (b, y) in sorted(basis.items()):
                if v[k]:
                    a = [(t + v[k] * s) % p for t, s in zip(a, y)]
                    v = [(t - v[k] * s) % p for t, s in zip(v, b)]
            if any(v):
                add.add(i)
            arcs[i] = {j for j in common_set if i in add or a[j]}
        return add, arcs

    while True:
        sources, two = exchanges(2)
        sinks, three = exchanges(3)
        seen = {i: [i] for i in sorted(sources)}
        queue = deque(seen)
        while queue:
            i = queue.popleft()
            if i in sinks:
                common_set.symmetric_difference_update(seen[i])
                assert len(common_set) == rank(2, common_set) == rank(3, common_set)
                break
            nxt = three[i] if i not in common_set else {k for k in E - common_set if i in two[k]}
            for j in sorted(nxt - seen.keys()):
                seen[j] = seen[i] + [j]
                queue.append(j)
        else:
            A = E - seen.keys()
            bound = [rank(2, A), rank(3, E - A)]
            assert sum(bound) == len(common_set)
            break
    bases = []
    for p in (2, 3):
        ids, cols = echelon(rows, p, sorted(common_set) + sorted(E - common_set))
        minor = [[v[j] for j in cols] for v in rows]
        ranks = [len(echelon(minor, q, ids)[0]) for q in (2, 3)]
        assert ranks[p - 2] == len(ids)
        det = determinant([minor[i] for i in ids])
        assert det % p
        bases.append([ids, cols, ranks, det, [val(det, q) for q in (2, 3)]])
    U = set(bases[0][0]) | set(bases[1][0])
    assert len(U) == sum(len(b[0]) for b in bases) - len(common_set)
    return dict(common=sorted(common_set), union=sorted(U), cut=sorted(A), bound=bound, bases=bases)


def supports(p):
    rows = []
    for bases in ((2, 4), (4, 16), (2, 4, 16), tuple(sorted({i for i, j in p.keys}))):
        for loss in ((), ((4, 6), (4, 8)), ((4, 6), (4, 8), (16, 3)), ((2, 15), (2, 16), (10, 4))):
            keys = [(i, j) for i, j in p.keys if i in bases and (i, j) not in loss]
            a = [p.rows[i][j] for i, j in keys]
            rows.append([keys, shared(a)])
    return rows


EDGES = tuple(combinations(range(4), 2))


def choices(loss):
    best = min(loss)
    return tuple(i for i, v in enumerate(loss) if v == best)


def futures(values):
    """The first restoration is chosen among three losses before a fourth arrives."""
    n = 47
    logs = Counter()
    witness = None
    masks = []
    for triple in combinations(range(n), 3):
        worst = [0] * 3
        local = []
        for j in range(n):
            if j in triple:
                continue
            # Restoration of i forces the final pair to avoid i.
            x, y, z = triple
            xy, xz, yz = values[x, y], values[x, z], values[y, z]
            a, b, c = values[x, j], values[y, j], values[z, j]
            v = [min(yz, b, c), min(xz, a, c), min(xy, a, b)]
            best = min(v)
            worst = [max(t, x - best) for x, t in zip(v, worst)]
            local.append([j, v])
        logs[min(worst)] += 1
        common = sum(1 << i for i, h in enumerate(worst) if h == 0)
        masks.append(common)
        assert all((common >> h & 1) == all(v[h] == min(v) for j, v in local) for h in range(3))
        if min(worst) > 0 and witness is None:
            witness = [triple, worst, local]
    return dict(histogram=sorted(logs.items()), failure=witness, common=masks)


def minimax(allcost, winner, actual):
    """Compare first-action recommendations, assuming exact recourse once disclosed."""
    keys = list(combinations(range(47), 2))
    triples = list(combinations(range(47), 3))

    def outcomes(scores):
        M = [[0] * 47 for _ in range(47)]
        for (i, j), v in zip(keys, scores):
            M[i][j] = M[j][i] = v
        out = []
        for x, y, z in triples:
            a, b, c = M[x], M[y], M[z]
            i, j, k = a[y], a[z], b[z]
            A = B = C = 0
            for h in range(47):
                if h == x or h == y or h == z:
                    continue
                X, Y, Z = min(k, b[h], c[h]), min(j, a[h], c[h]), min(i, a[h], b[h])
                w = min(X, Y, Z)
                if X - w > A:
                    A = X - w
                if Y - w > B:
                    B = Y - w
                if Z - w > C:
                    C = Z - w
            out.append((A, B, C))
        return out

    real = outcomes(actual)
    modes = ("common", "first", "ties", "bill")
    rivals = [i for i in range(30) if i != winner]
    minimum = {}
    counter = {}

    @cache
    def assess(score):
        predicted = outcomes(score)
        fails = Counter()
        for x, y in zip(real, predicted, strict=True):
            fails["common"] += tuple(i for i, v in enumerate(x) if not v) != tuple(
                i for i, v in enumerate(y) if not v
            )
            fails["first"] += x[y.index(min(y))] != min(x)
            fails["ties"] += choices(x) != choices(y)
            fails["bill"] += min(x) != min(y)
        return fails

    for k in range(3):
        for active in combinations(rivals, k):
            values = tuple(v[winner] - min(v[h] for h in (winner, *active)) for v in allcost)
            fails = assess(values)
            for goal in modes:
                if fails[goal]:
                    continue
                winners = minimum.setdefault(goal, [])
                if not winners or len(winners[0]) == k:
                    winners.append(active)
            if k <= 1:
                counter[str(active)] = fails
        if len(minimum) == len(modes):
            break
    assert len(minimum) == len(modes)
    return dict(minimum=minimum, singletons=counter, distinct=assess.cache_info().currsize)


def audit(allcost, winner, prior_rival):
    n = 47
    keys = list(combinations(range(n), 2))
    loc = {v: i for i, v in enumerate(keys)}
    # Each child retains the two addresses complementary to the restored pair.
    quads = [
        tuple(loc[e] for e in reversed(tuple(combinations(q, 2))))
        for q in combinations(range(n), 4)
    ]
    values = [v[winner] - min(v) for v in allcost]
    full = [choices([values[k] for k in s]) for s in quads]
    counts = Counter(map(len, full))

    def scores(rivals):
        return [
            v[winner] - min(v[winner], *(v[h] for h in rivals)) if rivals else 0 for v in allcost
        ]

    def first_bad(pred, goal, tests):
        if goal == "prices":
            return next((i for i in tests if pred[i] != values[i]), None)
        for i in tests:
            sub = quads[i]
            w = [pred[k] for k in sub]
            if goal == "tie":
                wrong = choices(w) != full[i]
            else:
                wrong = w.index(min(w)) not in full[i]
            if wrong:
                return i
        return None

    certificates = []
    for goal in ("one", "tie", "prices"):
        obstructions = []
        for size in range(30):
            winners = []
            for rivals in combinations([i for i in range(30) if i != winner], size):
                pred = scores(rivals)
                j = first_bad(pred, goal, obstructions)
                if j is None:
                    j = first_bad(pred, goal, range(len(keys) if goal == "prices" else len(quads)))
                    if j is not None:
                        obstructions.append(j)
                if j is None:
                    winners.append(rivals)
            if winners:
                break
        for n0 in range(size):
            for r in combinations([i for i in range(30) if i != winner], n0):
                assert first_bad(scores(r), goal, obstructions) is not None
        certificates.append(dict(goal=goal, winners=winners, tests=obstructions))
    controls = {}
    for name, pred in (
        ("one", scores((prior_rival,))),
        ("gap", [v[winner] - v[prior_rival] for v in allcost]),
    ):
        stats = Counter()
        example = None
        for i, s in enumerate(quads):
            v = [pred[k] for k in s]
            j = v.index(min(v))
            loss = values[s[j]] - values[s[full[i][0]]]
            stats["miss"] += bool(loss)
            stats["regret"] += loss
            stats["ties"] += choices(v) != full[i]
            if loss and example is None:
                example = [i, s, v, [values[k] for k in s], j]
        controls[name] = dict(counts=stats, example=example)
    costs = {(i, j): v for pair, v in zip(keys, values) for i, j in (pair, pair[::-1])}
    return dict(
        certificates=certificates,
        controls=controls,
        ties=sorted(counts.items()),
        undisclosed=futures(costs),
        minimax=minimax(allcost, winner, values),
    )


def run(times, inputs):
    p = Pricing()
    prior = json.loads((ARCHIVE / "packing.json").read_text())
    assert len(p.keys) == 47 and list(map(list, p.pairs)) == prior["order"]
    rows = []
    for t in prior["tables"]:
        start = perf_counter()
        allcost = []
        for pair, record in zip(combinations(p.keys, 2), t["pairs"], strict=True):
            c = p.costs(pair, t["joint"])
            assert list(map(list, pair)) == record[0]
            assert c[t["winner"]] - min(c) == record[1][2]
            assert [i for i, v in enumerate(c) if v == min(c)] == record[1][1]
            allcost.append(c)
        times[str(t["joint"]) + "_prices"] = perf_counter() - start
        start = perf_counter()
        data = audit(allcost, t["winner"], t["rival"])
        times[str(t["joint"]) + "_audit"] = perf_counter() - start
        rows.append(dict(joint=t["joint"], winner=t["winner"], costs=allcost, **data))
    assert prior["tables"][1]["audit"]["errors"][0][2] == 63
    start = perf_counter()
    support = supports(p)
    times["supports"] = perf_counter() - start
    return dict(
        keys=p.keys, order=p.pairs, rows=rows, support=support, control=prior["tables"][1]["audit"]
    )

"""LXI. Antichains of physical arrivals after repeated outsider insertions."""

from collections import Counter
from itertools import combinations

from ..fiftynine.durable import hits
from ..fiftyseven.choicesbase import past
from ..fiftysix import retained as pur
from .observations import emit


def dilworth(points):
    """Primal and dual witnesses. The labels index distinct incidence sets."""
    succ = {x: [y for y in points if x != y and x & y == x] for x in points}
    before = {}

    def augment(x, done):
        for y in succ[x]:
            if y not in done:
                done.add(y)
                if y not in before or augment(before[y], done):
                    before[y] = x
                    return True
        return False

    for x in points:
        augment(x, set())
    after = {x: y for y, x in before.items()}
    chains = []
    for x in points:
        if x not in before:
            line = [x]
            while x in after:
                x = after[x]
                line.append(x)
            chains.append(line)
    left = set(points) - set(after)
    right = set()
    while True:
        candidates = {y for x in left for y in succ[x]} - right
        if not candidates:
            break
        right.update(candidates)
        left.update(before[y] for y in candidates)
    antichain = [x for x in points if x in left - right]
    assert len(antichain) == len(chains)
    assert all(x & y not in (x, y) for x, y in combinations(antichain, 2))
    assert {x for line in chains for x in line} == set(points)
    return chains, antichain, [x for x in points if not succ[x]]


def trial(mode, data, masks, raw, sig, arrivals):
    chart = pur.letters(mode, data, masks)[0]
    K = list(chart)
    prior = past(60, "observations_arrivals")[mode]
    old = prior["scripts"][0][2][0]
    fixed = [180, 809, 845]
    base = [g for g in (450, 486, 563, 576, 702, 774) for _ in range(10)]
    base[20:30] = [w for w in range(559, 564) for _ in range(2)]
    U = pur.union(K[i] for i in base)
    X = [x & ~U for x in K]
    assert len([x for x in X if x]) == 1080
    F = base.copy()
    for t, (r, a, b, j, c, n) in enumerate(old[:6]):
        F[r] = a
        assert len(hits([K[i] for i in F], 9 - t)) == n
    assigned = [F[i] for i in range(60) if i not in (40, 50, 51)]
    assert (
        min(Counter(assigned).values()) >= 2 and pur.union(K[i] for i in assigned) == U
    )
    # In every replacement with a repeated outsider the incoming clause pays
    # at thresholds three and two. Every other occupied support occurs twice.
    for i in range(60):
        assert raw[prior["issue"][i][1]]
    raw_id = {v: [] for v in sig}
    for t, q in enumerate(sig):
        raw_id[q].append(t)

    def fee(seat, i):
        order = raw[prior["issue"][seat][1]]
        return min(
            (len(pur.swaps(order, raw[t])), t, [a, b, c])
            for a, b, c in chart[K[i]]
            if (c, b) in arrivals
            for t in raw_id[a]
        )

    palette = [i for i, x in enumerate(X) if x]
    charges = {i: fee(51, i)[0] for i in palette}
    assert [charges[i] for i in fixed] == [5, 0, 7]
    classes = {}
    for i in palette:
        classes.setdefault(X[i], []).append(i)
    pts = list(classes)
    chains, antichain, maxima = dilworth(pts)

    def rep(x):
        return min(classes[x], key=lambda i: (charges[i], i))

    def apart(i, j):
        return bool(X[i] & ~X[j])

    rescue = [i for i in palette if all(apart(i, j) for j in fixed)]
    extend = [i for i in rescue if all(apart(j, i) for j in fixed)]

    def best(s):
        return min(((charges[i], i) for i in s), default=None)

    def experiment(moves):
        paths = []
        for i in moves:
            H = F.copy()
            trace = []
            for r, t in ((40, 3), (50, 2)):
                H[r] = i
                pay = len(hits([K[x] for x in H], t))
                assert pay >= t
                trace.append([r, i, *fee(r, i), pay])
            outcomes = []
            for j in moves:
                H[51] = j
                score = len(hits([K[x] for x in H], 1))
                assert score == apart(j, i)
                outcomes.append([51, j, *fee(51, j), score])
            paths.append([trace, outcomes])
        return paths

    witness = [*fixed] + ([best(extend)[1]] if extend else [])
    ant = [rep(x) for x in antichain]
    sizes = Counter(X)
    dist = Counter()
    for i in palette:
        dist[sum(len(q) for y, q in classes.items() if not X[i] & ~y)] += 1
    assert min(dist) == min(sizes[x] for x in maxima)
    # Restrict the budget at the final decision. Old histories can still
    # contain an arbitrary earlier insertion in the principal-ideal test.
    schedule = []
    for cost in sorted(set(charges.values())):
        allowed = [x for x in pts if charges[rep(x)] <= cost]
        inv, anti, top = dilworth(allowed)
        counts = [sum(sizes[y] for y in pts if (x & y) == x) for x in top]
        schedule.append(
            [
                cost,
                len(allowed),
                len(top),
                len(inv),
                min(counts),
                [rep(x) for x in anti],
            ]
        )
    return {
        "antichain": ant,
        "chains": [[rep(x) for x in row] for row in chains],
        "maxima": [[rep(x), len(classes[x])] for x in maxima],
        "supports": [
            [rep(x), classes[x], [rep(y) for y in pts if x & y == x]] for x in pts
        ],
        "refusal_histogram": sorted(dist.items()),
        "schedule": schedule,
        "rescue": [len(rescue), best(rescue)],
        "extend": [len(extend), best(extend)],
        "witness": witness,
        "paths": experiment(witness),
        "small": experiment(ant[:4]),
    }


def run():
    data = pur.past(54, "priorityclauses")
    masks = [pur.expand(q, len(data["marks"])) for q in data["parts"]]
    raw, sig, _, arrivals = pur.alphabets()
    return {m: trial(m, data, masks, raw, sig, arrivals) for m in ("first", "recent")}


if __name__ == "__main__":
    emit(run)

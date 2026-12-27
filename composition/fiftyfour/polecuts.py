"""Integer enclosures, nearest collisions and minimum paid covers by one or two scalars."""

from collections import Counter
from itertools import pairwise
from subprocess import check_output

from ._principal import BASE, PREC, SENSORS, N, lists, moment
from ._prioritysets import build


def labels(X, j, k, depth=52):
    n = len(X[0])
    Y = [(0, 0)] + [moment(x, j, k) for x in BASE]
    A = []
    left = n * N if j == 0 or k == 0 else 0
    for i, u in enumerate(X):
        a, b = (sum(Y[x][g] for x in u) - left for g in range(2))
        A.append((a, b, i))
    power = A[-1][1].bit_length() - PREC
    assert power == A[-1][0].bit_length() - PREC
    shift = PREC + power - depth
    W = [a >> shift for a, _, _ in A]
    assert all(w == b >> shift for w, (_, b, i) in zip(W, A))
    return W, power, A


def small_gap(X, A):
    pairs = sorted(A)
    v = sorted((c - b, d - a, i, j) for (a, b, i), (c, d, j) in pairwise(pairs))
    if v[0][0] <= 0:
        return None
    h = min(y for x, y, *_ in v)
    u = [(X[i], X[j]) for x, y, i, j in v if x <= h]
    return {"lower": v[0][0], "upper": h, "count": len(u), "examples": u[:2]}


def sample(exe, n):
    X = lists(n)
    data = []
    ranges = []
    for j, k in SENSORS:
        x, r, a = labels(X, j, k)
        data.append(x)
        ranges.append(r)
        if (j, k) == (2, 2):
            gap = small_gap(X, a)
    inp = (
        f"{len(X)} {len(SENSORS)}\n"
        + "\n".join(" ".join(map(str, row)) for row in data)
        + "\n"
    )
    answers = check_output([exe], input=inp, text=True).splitlines()
    trials = []
    for line in answers:
        i, j, b, *cuts = map(int, line.split())
        trials.append((i, j, b, cuts))
    assert len(trials) == len(SENSORS) * (len(SENSORS) + 1) // 2
    single = [v if v < 200 else None for i, j, v, _ in trials if i == j]
    by_pair = [x for x in trials if x[0] != x[1] and x[2] < 200]
    # The upper envelopes price only useful cuts. Exclude a second
    # purchase when the first alone already determines the list.
    available = min(v for v in single if v)
    best = min([available] + [b for _, _, b, _ in by_pair])
    ties = []
    for i, j, b, cuts in trials:
        if b != best:
            continue
        for k in cuts:
            t = tuple(
                (a >> (52 - k), c >> (52 - b + k)) for a, c in zip(data[i], data[j])
            )
            assert len(set(t)) == len(X)
            ties.append([i, k, j, b - k])
    return {
        "n": n,
        "bound": (len(X) - 1).bit_length(),
        "ranges": ranges,
        "single": single,
        "target_gap": gap,
        "cheapest_one": available,
        "cheapest": best,
        "ties": ties,
        "pair_spectrum": sorted(Counter(x[2] for x in by_pair).items()),
    }


def run(times, inputs):
    with build("polecuts") as exe:
        return {
            "sensors": SENSORS,
            "denominator": N,
            "trials": [sample(exe, n) for n in range(1, 7)],
        }

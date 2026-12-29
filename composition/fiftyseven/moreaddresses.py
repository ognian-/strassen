"""A missing partial-diagram degree chooses the address to move."""

from collections import Counter
from functools import cache
from itertools import combinations
from time import perf_counter

from ..fiftysix.splitdegree import canonical, observation
from ._address import exact, profile

WEIGHTS = ((1, 1, 1), (1, 1, 2), (1, 1, 3), (1, 2, 2), (1, 2, 3), (1, 2, 4))


@cache
def cause(n, P):
    results = []
    for j in range(len(P) // 2, max(0, len(P) - n // 2) - 1, -1):
        A = observation(P, j)
        k, g = exact(A)
        results.append([j, A.shape[1], k, g])
        if k or g:
            break
    return results


def move(n, t):
    counts = Counter()
    passing = []
    example = {}
    for s in combinations(range(n), t):
        P = tuple(i for i in range(n) if i not in s)
        R = cause(n, canonical(P))
        j, _, k, g = R[-1]
        key = (j if k or g else -1, k, tuple(g))
        counts[key] += 1
        example.setdefault(key, [s, R])
        if not k and not g:
            passing.append(s)
    summary = [
        [j, k, g, q, example[j, k, g]] for (j, k, g), q in sorted(counts.items())
    ]
    return {"census": summary, "passing": passing}


def stages(n):
    k = n // 2
    low = k - 2 if n == 12 else k - 3
    previous = move(n, low)
    here = move(n, low + 1)
    assert not previous["passing"] and here["passing"]
    picked = here["passing"][0]
    keys = [tuple(1 << j for j in range(len(picked)))]
    keys.append((*keys[0][:-1], sum(keys[0][:-1])))
    earlier = []
    for r in range(len(picked)):
        old = picked[:r] + picked[r + 1 :]
        P = tuple(i for i in range(n) if i not in old)
        earlier.append([picked[r], old, cause(n, canonical(P))])
    data = {
        "one_fewer": previous,
        "current": here,
        "picked": picked,
        "address": earlier,
        "raw": [[w, profile(n, picked, w)] for w in keys],
    }
    if n == 10:
        counts = Counter()
        witnesses = {}
        for marks in here["passing"]:
            for w in WEIGHTS:
                p = profile(n, marks, w)
                item = (
                    w,
                    p["subset"][0],
                    p["primitive"][0],
                    p["raw"][0],
                    tuple(p["raw"][1]),
                    p["restricted"][0],
                    tuple(p["restricted"][1]),
                )
                counts[item] += 1
                witnesses.setdefault(item, [marks, p])
        data["types"] = [[*k, v, witnesses[k]] for k, v in sorted(counts.items())]
    return data


def run(times, inputs):
    result = {}
    for n in (10, 12):
        t = perf_counter()
        result[str(n)] = stages(n)
        times[str(n)] = perf_counter() - t
    return result

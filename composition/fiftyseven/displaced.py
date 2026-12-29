"""Prediction of lost endpoints at a displaced one-fifth seam."""

from collections import Counter
from itertools import product

from ..fiftyfive.ringhistory import address
from ..fiftyfive.ringtrace import heat
from ..fortyseven.common import get
from ..lv_pilot.radius import guard, path, word
from .seampick import LAPS, masses, rational

REQUIRES = ("seampick",)
S = 10**60


def cutoff(j, cap):
    a = 15 - j
    w = ()
    while guard(w) <= cap:
        b = a % 2
        w += (b,)
        a = (a * (1 + 2 * b) + 5 * b) // 2
        assert len(w) < 128
    start = len(w)
    data = {}
    for suffix in ((), LAPS):
        ks = [
            k for k in range(8, start + 5, 4) if guard(rational(k, j) + suffix) <= cap
        ]
        data[len(suffix)] = ks
    return [start, guard(w), data]


def shifts(w, memo):
    r = []
    for a, b in ((0, 1), (1, 2)):
        x = w[a]
        y = w[b]
        low, high = memo[x]
        s, t = memo[y]
        r.append([s - high, t - low])
    return r


def record(k, s, q, cap, D, chosen):
    N = 1 << k
    first = (N // 4 - 1) ** 2 + 2
    L = N // 5
    ends = []
    physical = []
    for j in range(3):
        n = first + j * L
        expected, ones, small, large, prefix = q[j]
        w = word(n, k)
        assert "".join(map(str, w)) == expected
        assert sum(w) == ones and guard(w + s) == (large if s else small)
        assert guard(w[:-1]) == prefix
        lift = (address(w + s) - n) % (N << len(s))
        assert lift % N == 0
        z = n + lift
        assert word(z, k + len(s)) == w + s
        ends.append(w + s)
        physical.append([n, z, list(path(z, k + len(s)))[k:]])
    kept = [guard(w) <= cap for w in ends]
    answer = {"endpoints": physical, "kept": kept}
    for key, pair in (("unit", (1, 1)), ("old", (5, 6)), ("new", (4, 7))):
        x, y = pair
        B = {
            w: (v, v)
            for w, f in zip(ends, kept, strict=True)
            for v in [int(f) * x ** w.count(0) * y ** sum(w)]
        }
        answer[key] = [a for a, _ in shifts(ends, B)]
    curves = {}
    for sign, m in D.items():
        C = {w: m[w] if f else (0, 0) for w, f in zip(ends, kept, strict=True)}
        curves[sign] = shifts(ends, C)
    answer["curves"] = curves
    answer["selected"] = curves[chosen]
    if k == 8:
        sets = []
        for c in (0, 1):
            ww = [word(first + c + i, k) + s for i in range(2 * L)]
            groups = []
            for j in (0, 1):
                T = [v for v in ww[j * L : (j + 1) * L] if guard(v) <= cap]
                weights = [
                    [sum(m[v][i] for v in T) for i in (0, 1)] for m in D.values()
                ]
                groups.append(
                    [
                        len(T),
                        sum(5 ** v.count(0) * 6 ** sum(v) for v in T),
                        sum(4 ** v.count(0) * 7 ** sum(v) for v in T),
                        weights,
                        heat([v.count(0) for v in T], k + len(s)),
                    ]
                )
            sets.append(groups)
        for i, k1 in enumerate(("unit", "old", "new")):
            assert [b[i] - a[i] for a, b in zip(*sets, strict=True)] == answer[k1]
        answer["clips"] = sets
    return answer


def run(times, inputs):
    panel = get("seampick", inputs)
    H = panel["endpoints"]
    chosen = panel["chosen"]
    words = {
        rational(k, j) + s
        for k in range(8, 25, 4)
        for j in range(3)
        for s in ((), LAPS)
    } | {w + s for w in product((0, 1), repeat=8) for s in ((), LAPS)}
    D = {i: masses(i, words, S) for i in (-1, 0, 1)}
    allcases = {}
    stopping = {}
    changes = Counter()
    for cap in (70, 94):
        for j in range(3):
            stopping[f"{cap}/{j}"] = cutoff(j, cap)
        for key, q in H.items():
            for s in ((), LAPS):
                item = record(int(key), s, q, cap, D, chosen)
                allcases[f"{key}/{cap}/{len(s)}"] = item
                for i, t in enumerate(item["unit"]):
                    signs = []
                    for d in D:
                        a, b = item["curves"][d][i]
                        assert a > 0 or b < 0 or a == b == 0
                        signs.append(int(a > 0) - int(b < 0))
                    changes[(t, *signs)] += 1
    return {
        "scale": S,
        "stopping": stopping,
        "cases": allcases,
        "changes": [[*a, b] for a, b in sorted(changes.items())],
    }

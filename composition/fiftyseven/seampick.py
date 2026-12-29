"""Choose an anchored interpolation on a complete binary address set."""

from fractions import Fraction as Q
from itertools import product

from ..fiftyfour import perturb as p
from ..fortyseven.common import past
from ..lv_pilot.radius import guard, word

S = 10**24
LAPS = (0, 1, 0, 1)


def masses(sign, targets, scale=S):
    """Directed evaluation on the suffix tree, including the empty address."""
    values = {(): (5 * p.R, 5 * p.R, scale, scale)}
    for w in sorted(targets):
        for j in range(len(w) - 1, -1, -1):
            v = w[j:]
            if v in values:
                continue
            a, b, low, high = values[v[1:]]
            t = v[0]
            m, n = (b, a) if t else (a, b)
            l = p.root(m, t, sign)[0]
            r = p.root(n, t, sign)[1]
            f, g = p.enclosure(l, r, sign)
            assert 3 * p.M < f <= g < 16 * p.M
            values[v] = (l, r, low * p.M // g, -((-high * p.M) // f))
            if p.center.cache_info().currsize > 32000:
                p.center.cache_clear()
    p.center.cache_clear()
    return {w: values[w][2:] for w in targets}


def rational(k, j):
    N = 1 << k
    b = ((15 - j) * pow(5, -1, N)) % N
    v = word(b, k)
    return v[:-1] + (1 - v[-1],)


def predict():
    data = {}
    for k in range(8, 25, 4):
        rows = []
        for j in range(3):
            a = rational(k, j)
            rows.append(
                [
                    "".join(map(str, a)),
                    sum(a),
                    guard(a),
                    guard(a + LAPS),
                    guard(a[:-1]),
                ]
            )
        data[str(k)] = rows
    return data


def run(times, inputs):
    old = past(55, "ringtrace")["jet7"]
    panel = {}
    ranks = []
    terms = list(product((0, 1), repeat=8))
    for sign, record, _ in old:
        D = masses(sign, terms)
        data = {
            k: [sum(z[i] for w, z in D.items() if guard(w) <= k) for i in range(2)]
            for k in (70, 94, 256)
        }
        assert all(data[k] == [l, r] for k, l, r in record)
        low = 1 - Q(data[70][1], data[256][0])
        high = 1 - Q(data[70][0], data[256][1])
        ranks.append((low, high, sign))
        panel[sign] = {"mass": data, "loss": [str(low), str(high)]}
    ranks.sort()
    assert ranks[-1][0] > ranks[-2][1]
    return {"panel": panel, "chosen": ranks[-1][-1], "endpoints": predict()}

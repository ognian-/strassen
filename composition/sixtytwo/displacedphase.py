"""Integer threshold for local inverse-row lengths on the displaced nine sites."""

from fractions import Fraction as Q
from itertools import combinations

from ..sixtyone.calibrations import old
from ..sixtyone.displacedphase import PRICE, T, V, assess, language
from ._write import emit


def condition(x, y):
    return (1 + x * x) * (1 + y * y) / (2 * abs((x - y) * (1 + x * y)))


def phase(data):
    L = language(data["chart"])
    sign = data["chart"]["sign"]
    line = [tuple(Q(v, T) for v in m[:3]) for m in L["bdi", "b", "e"]]
    bill = data["reports"]["localone"][1][0][1]
    q = Q("2.414213562373095048801")
    assert (q - 1) ** 2 < 2
    H = Q(bill, PRICE) / q
    delta = Q(500, T)

    # Bound a half-tangent w and its involute separately before comparing them.
    def side(interchange):
        def limit(d):
            cuts = []
            for a, b, c in line:
                if interchange:
                    b, c = c, b
                for s in (-1, 1):
                    slope = s * c * d - delta
                    if slope > 0:
                        cuts.append((H + 2 * delta - s * (a + b)) / slope)
            return min(cuts)

        return limit(-1), limit(1)

    M, U = side(False)
    N, Z = side(True)
    lo, hi = -V(-N), M
    assert 1 < lo < hi < 4 and hi - lo < Q("0.0000001")
    assert 1 < U < Q("1.000016") and 1 < Z < Q("1.000016")
    assert 2 * (hi - lo) < Q(1, 62821)

    # The 23 pair. In the short w branch |w|<1.01. Use a single bound
    # for all errors after clearing the denominator.
    def cut(d):
        tests = []
        for j, (a, b, c) in enumerate(line):
            for s in (-1, 1):
                bounds = []
                for x in (lo, hi):
                    p = s * (a + b - c * x) - H * d - 30 * delta
                    r = s * (-x * a + b * x + c) + H * d * x
                    if d * r > 0:
                        bounds.append(-p / r)
                if len(bounds) == 2:
                    tests.append((max(d * z for z in bounds), j, s))
        return min(tests)

    top = cut(1)
    bottom = cut(-1)
    assert top[0] < Q("0.000001") and bottom[0] < Q("-0.999999")
    lower = min(condition(V(Z), Q(0)), condition(U, Q(1)), Q(500000))
    assert lower > 62821
    U0 = {k: Q(u) for k, (u, w) in data["designs"]["localone"].items()}
    W = {k: Q(w) for k, (u, w) in data["designs"]["localone"].items()}
    W["b"] = Q("1.00001591812") if sign < 0 else Q("-0.00000795904")
    measured = assess(L, U0, W)[1][0]
    assert (measured[0] + 10**6) * PRICE < bill * T
    peak = max(
        (condition(x, y), k)
        for k in W
        for x, y in combinations((Q(0), Q(1), U0[k], W[k]), 2)
    )
    assert peak[0] < 62822 and peak[1] == "b"
    chosen = W["b"]
    W["b"] = Q("1.000007102047")
    shared = assess(L, U0, W)[1][0]
    assert (shared[0] + 10**6) * PRICE < bill * T
    before = max(
        condition(x, y)
        for k in W
        for x, y in combinations((Q(0), Q(1), U0[k], W[k]), 2)
    )
    assert before < 140805
    return {
        "sign": sign,
        "target": bill,
        "intervals": list(map(str, [lo, hi, V(Z), U])),
        "contacts": [z[1:] for z in (top, bottom)],
        "lower": str(lower),
        "fourth": str(chosen),
        "early": [str(W["b"]), str(before), shared],
        "upper": str(peak[0]),
        "measured": measured,
    }


def run():
    data = [phase(d) for d in old(61, "displacedphase")]
    bounds = [list(map(Q, d["intervals"])) for d in data]
    assert bounds[1][1] < bounds[0][0]
    assert condition(Q(0), max(x[2] for x in bounds)) > 160526
    assert condition(Q(1), min(x[3] for x in bounds)) > 140804
    return data


if __name__ == "__main__":
    emit(run)

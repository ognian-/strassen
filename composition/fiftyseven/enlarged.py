"""Sharp radius allowance for the 37 hidden requirements at fixed public phases."""

from fractions import Fraction as Q
from itertools import product
from math import ceil, floor

from ..fiftyfive.ringhistory import observations
from ..fortyseven.common import past
from ..lv_pilot.radius import guard, path, word


def merge(parts, closed):
    out = []
    for a, b in sorted(parts):
        if a > b or a == b and not closed:
            continue
        if out and out[-1][1] >= a:
            # Touching open ends may be separated when backtracking a witness.
            if not closed and a == out[-1][1]:
                out.append((a, b))
            else:
                x, y = out.pop()
                out.append((x, max(y, b)))
        else:
            out.append((a, b))
    return out


def allowed(i, j, p, q):
    m = (5 * p) // (2 * q)
    return range(-m + (2 * j - 3 * i + m) % 4, m + 1, 4)


def steps(request, width, closed, fixed=True):
    p, q = width.as_integer_ratio()
    trace = []
    for t, symbol in enumerate(request):
        row = {}
        for j in range(4) if symbol is None else (symbol,):
            if t:
                w = p << t
                I = merge(
                    (
                        (max(-w, 3 * a + d * (q << t)), min(w, 3 * b + d * (q << t)))
                        for i, cells in trace[-1].items()
                        for d in allowed(i, j, p, q)
                        for a, b in cells
                    ),
                    closed,
                )
            else:
                I = [(-q, q)] if fixed else [(-p, p)]
            if I:
                row[j] = I
        trace.append(row)
        if not row:
            break
    return trace


def witness(request, width, closed, fixed=True):
    p, q = width.as_integer_ratio()
    trace = steps(request, width, closed, fixed)
    j = min(trace[-1])
    a, b = trace[-1][j][0]
    x = Q(a + b, q << len(request))
    shifts = []
    errors = [x]
    symbols = [j]
    for t in range(len(request) - 2, -1, -1):
        i, d, x = next(
            (i, d, y)
            for i, cells in trace[t].items()
            for d in allowed(i, j, p, q)
            for y in [(x - d) * 2 / 3]
            for z in [y * (q << t)]
            if any(a <= z <= b if closed else a < z < b for a, b in cells)
        )
        shifts.append(d)
        j = i
        symbols.append(i)
        errors.append(x)
    return symbols[::-1], errors[::-1], shifts[::-1]


def optimum(request, fixed=True):
    lo, hi = Q(1), Q(2)
    assert not steps(request, lo, True)[-1] and steps(request, hi, False)[-1]
    n = len(request) - 1
    bound = 3**n + 2**n
    while (hi - lo) * 4 * bound**2 >= 1:
        mid = (lo + hi) / 2
        if steps(request, mid, True, fixed)[-1]:
            hi = mid
        else:
            lo = mid
    width = ((lo + hi) / 2).limit_denominator(bound)
    valid = steps(request, width, True, fixed)
    failed = steps(request, width, False, fixed)
    assert valid[-1] and not failed[-1]
    labels, errors, delta = witness(request, width, True, fixed)
    equality = [
        j for j, x in enumerate(errors) if abs(x) == (1 if fixed and not j else width)
    ]
    assert len(equality) >= 2
    return width, {
        "symbols": labels,
        "error": list(map(str, errors)),
        "deltas": delta,
        "sharp": equality,
        "end": valid[-1],
        "open_dies": len(failed),
    }


def actual(request, width):
    L = len(request)
    labels, errors, delta = witness(request, width, False)
    z = labels[-1]
    for j, d in enumerate(reversed(delta)):
        modulus = 1 << (j + 3)
        z = (2 * z - d) * pow(3, -1, modulus) % modulus
    gap = min(1 - abs(errors[0]), width - max(abs(x) for x in errors))
    H = 1 << (5 * L + gap.denominator.bit_length())
    step = 1 << (L + 1)
    for j in range(10000):
        r = H + z + step * j
        R = [r]
        for d in delta:
            assert (3 * R[-1] + d) % 2 == 0
            R.append((3 * R[-1] + d) // 2)
        assert [x % 4 for x in R] == labels
        n = (floor((2 * r - errors[0]) ** 2 / 4**L) + 1) * 4**L - 1
        if any(
            observations(n, stride - 1, ordinary, c, 4)
            != (request[0],) + (0,) * (stride - 1)
            for ordinary, c in product((False, True), (1, 2))
            for stride in [4 if ordinary else 2]
        ):
            continue
        assert all(word(n, 2 * L))
        for ordinary in (False, True):
            nodes = tuple(path(n, (4 if ordinary else 2) * (L - 1), ordinary))
            for k, s in enumerate(R):
                value = nodes[(4 if ordinary else 2) * k]
                assert (2 * s - width) ** 2 < value + 1 < (2 * s + width) ** 2
                for c in (1, 2):
                    assert (2 * s - width) ** 2 < value + 1 - c < (2 * s + width) ** 2
        return {
            "multiple": j,
            "n": str(n),
            "radii": list(map(str, R)),
            "symbols": labels,
        }
    raise AssertionError("no interior lift")


def run(times, inputs):
    old = past(56, "radialjoins")
    P = past(56, "publicray")
    request = old["assignment"]
    L = len(request)
    assert L == 49 and P["hidden"] == 37
    scores = []
    for i, _, n in P["lifts"]:
        a = request.copy()
        a[i] = None
        assert steps(a, Q(1), False)[-1]
        for b, c in product((False, True), (1, 2)):
            h = 4 if b else 2
            V = observations(int(n), h * (L - 1), b, c, 4)
            assert V[:h] == (request[0],) + (0,) * (h - 1)
            assert all(x is None or x == V[h * j] for j, x in enumerate(a))
        scores.append(i)
    assert scores == [i for i in range(1, L) if request[i] is not None]
    width, event = optimum(request)
    loose, control = optimum(request, False)
    larger = Q(ceil(width * 2**32) + 1, 2**32)
    assert width < larger < 2
    return {
        "verified": scores,
        "perturbed_public": [str(loose), control],
        "guard": guard((1,) * (2 * L)),
        "threshold": str(width),
        "radius": str(width / 2),
        "event": event,
        "test": str(larger),
        "actual": actual(request, larger),
    }

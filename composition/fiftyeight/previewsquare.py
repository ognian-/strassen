"""A square lower certificate needing only a known cycle and a binary notice."""

from fractions import Fraction
from functools import cache

from ..fiftyseven._runio import G, L, grammar, price
from ..liv_pilot.frames import START, VALUES, change

ORBIT = (17, 19, 23, 19)
LABELS = (7, 8, 9, 8)


def check_comparator():
    state = START
    prices = []
    for j in LABELS * 2:
        x = VALUES[j - 1]
        prices.append([price(state[1], x, w, j) for w in (4, 1)])
        state = change(G, state, j)
    assert prices == [[8, 7]] + [[5, 4]] * 7
    assert tuple(VALUES[j - 1] for j in LABELS) == ORBIT
    return prices


def minimum(a, b):
    return tuple(map(min, a, b))


def maximum(a, b):
    return tuple(map(max, a, b))


def reduce_charge(a, t):
    return tuple(x - t for x in a)


def operator(slope, date, fixed=None, chart=G, orbit=ORBIT):
    """Prepend one piece. A vector coordinate is the current online state.

    Dates 1 and 2 give a public notice before the action at that byte
    or the next unconsumed byte. Date 4 is ordinary one-byte preview.
    The price oracle and predictor are shared with the LVII upper proof.
    """
    S, A = grammar(chart)
    den, num = slope.denominator, slope.numerator
    stop = 5 * den + 4 * num
    follow = 9 * den + 5 * num

    @cache
    def costs(x, w):
        return tuple(tuple(den * price(q, x, w, j) for j in range(10)) for _, q in S)

    def pay(T, x, w):
        return tuple(
            min(c + T[j] for c, j in zip(C, R, strict=True))
            for C, R in zip(costs(x, w), A, strict=True)
        )

    def cut(H, Z):
        return minimum(pay(Z, 0, 1), pay(H, 0, 2))

    def step(state):
        U, V = state
        starts = []
        crossed = []
        for i, x in enumerate(orbit):
            # One or two positive bytes. The next piece begins with zero.
            j, k = (i + 1) % len(orbit), (i + 2) % len(orbit)
            y = orbit[j]
            R = reduce_charge(U[j], stop)
            T = reduce_charge(U[k], follow)
            Y = minimum(pay(T, y, 1), pay(reduce_charge(V[k], follow), 256 * y, 2))
            H0 = minimum(pay(R, x, 1), pay(reduce_charge(V[j], stop), 256 * x, 2))
            H1 = minimum(pay(Y, x, 1), pay(T, 256 * x + y, 2))
            if date == 4:
                # The last zero is unconsumed, so y has not yet been disclosed.
                H = maximum(H0, H1)
                Z = minimum(pay(maximum(R, Y), x, 2), pay(H, 0, 1))
                q = cut(H, Z)
                a = cut(Z, q)
            else:
                Z0 = minimum(pay(R, x, 2), pay(H0, 0, 1))
                Z1 = minimum(pay(Y, x, 2), pay(H1, 0, 1))
                q0, q1 = cut(H0, Z0), cut(H1, Z1)
                q = maximum(q0, q1)
                a0, a1 = cut(Z0, q0), cut(Z1, q1)
                if fixed == 4:
                    q, a = q0, a0
                elif fixed == 5:
                    q, a = q1, a1
                elif date == 1:
                    a = maximum(a0, a1)
                else:
                    assert date == 2
                    # One record must be committed before the bit.
                    a = cut(maximum(Z0, Z1), q)
            starts.append(a)
            crossed.append(q)
        return tuple(starts), tuple(crossed)

    return step


def certify(date, rate, fixed=None, parity=None):
    """Test matrix equality, including offsets, on all reachable phases."""
    take = range(4) if parity is None else range(parity, 4, 2)
    assert parity is None or fixed == 5
    step = operator(Fraction(rate), date, fixed)
    S, A = grammar(G)
    assert len(S) == len(A) == 24
    state = (((0,) * len(S),) * 4,) * 2
    seen = {}
    history = []
    for i in range(18):
        key = tuple(tuple(t[j] for j in take) for t in state)
        flat = [x for t in key for row in t for x in row]
        history.append([min(flat), key[0][0][0], max(flat)])
        if key in seen:
            return {
                "notice": date,
                "fixed": fixed,
                "parity": parity,
                "rate": rate,
                "repeat": [seen[key], i],
                "history": history,
                "potential": key,
            }
        seen[key] = i
        state = step(state)
    raise AssertionError("no periodic bound")


def committed():
    """The first action on a piece cannot survive until the gap as a variable."""
    from ..fiftyfour._lagproof import word

    rows = []
    for data, following in [((0,), 9), ((0, 0), 5)]:
        fixed = []
        for q in range(1, 10):
            records = [word(q, True, data, j) for j in range(10)]
            for r in range(8):
                widths = []
                for j, u in enumerate(records):
                    h = min(len(u), 8 * ((r + len(u) + following) // 8) - r)
                    assert h >= len(data) + 5
                    assert [
                        i for i, v in enumerate(records) if v.startswith(u[:h])
                    ] == [j]
                    widths.append(h)
                fixed.append([q, r, min(widths)])
        rows.append({"width": len(data), "following": following, "checks": fixed})
    return rows


def line_control():
    """Does the entire square obstruction transfer to the predicted line orbit?"""
    labels = (*range(1, 10), *range(8, 1, -1))
    orbit = tuple(VALUES[j - 1] for j in labels)
    s = START
    for i, j in enumerate(labels * 2):
        assert not i or j == s[1]
        s = change(L, s, j)
    S, _ = grammar(L)
    W = (((0,) * len(S),) * len(orbit),) * 2
    step = operator(Fraction(18, 5), 4, chart=L, orbit=orbit)
    trace = []
    for _ in range(16):
        W = step(W)
        v = [x for table in W for row in table for x in row]
        trace.append([min(v), max(v)])
    assert trace[-1] == [-57, -18]
    return {
        "orbit": orbit,
        "layers": trace,
        "upper": str(Fraction(18, 5) - Fraction(18, 400)),
    }


def run(times, inputs):
    S, _ = grammar(G)
    rows = [
        certify(4, "18/5"),
        certify(2, "18/5"),
        certify(1, "44/13"),
        certify(1, "53/16", 4),
        certify(1, "3", 5, 0),
        certify(1, "33/10", 5, 1),
    ]
    return {
        "orbit": ORBIT,
        "line": line_control(),
        "commitment": committed(),
        "bills": check_comparator(),
        "states": S,
        "certificates": rows,
    }

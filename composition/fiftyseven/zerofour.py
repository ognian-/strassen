"""Mixed-width prices on 000x blocks and bounds for unrestricted byte streams."""

from fractions import Fraction as Q
from tempfile import TemporaryDirectory

from ..liv_pilot.frames import VALUES
from . import _runio as h


def law(rows):
    assert rows and [r[:2] for r in rows] == [["l", j] for j in range(len(rows))]
    _, b, u, _, a = rows[-1]
    assert 0 <= a < b
    gain = u - rows[a][2]
    return {
        "start": a,
        "length": b - a,
        "gain": gain,
        "slope": str(Q(gain, 4 * (b - a))),
        "steps": [r[2:4] for r in rows],
    }


def cases(mode):
    for w in [0, 1]:
        X = h.OUTCOMES[mode, w]
        for c, r in [(w, 1), (w, 0), *([(0, 0)] if w else [])]:
            yield [0, w, c, r, 1, 0, 60, 0, len(X), *X]
        # Fixed terminal prices from a separate 31-step warm-up. These
        # affect bounded terms only. Compare full layers from then on.
        E = [*X, *[x for x in range(39) if x not in X]]
        yield [0, w, w, 0, 1, 0, 130, 31, len(X), *X, len(E), *E]


def fixed(mode, p, w):
    # Even perfect information is insufficient to reduce this cost if the
    # allowed widths are fixed. Start in any state for a lower bound.
    states, A = h.grammar(mode)
    n = len(states)

    def step(v, k, x, t=None):
        out = [10**9] * n if t is None else t
        for i, b in enumerate(v):
            for j, a in enumerate(A[i]):
                out[a] = min(out[a], b + h.price(states[i][1], x, k, j))
        return out

    a = [10**8] * n
    b = [0] * n
    last = 0
    history = {}
    costs = []
    for i in range(100):
        z = min(b)
        state = tuple(v - z for v in a + b), last
        if state in history:
            k = history[state]
            t = (i - k) * len(p)
            diff = z - costs[k] - 5 * t
            return [p, k, i, diff, str(Q(diff, 4 * t)), costs]
        history[state] = i
        costs.append(z)
        for label in p:
            for x in (0, 0, 0, VALUES[label - 1]):
                d = step(b, 1, x)
                if w:
                    d = step(a, 2, last * 256 + x, d)
                last = x
                a, b = b, d
    raise AssertionError("calibration orbit did not close")


def calibrate(mode, w):
    states, A = h.grammar(mode)
    seen = set()
    out = []
    for s in range(len(A)):
        order = []
        while s not in order:
            order.append(s)
            s = A[s][states[s][1]]
        orbit = [states[x][1] for x in order[order.index(s) :]]
        name = min(tuple(orbit[i:] + orbit[:i]) for i in range(len(orbit)))
        if name in seen:
            continue
        seen.add(name)
        out.append(fixed(mode, orbit, w))
    return out


def caps():
    # For big-endian words with positive high part we need only zero and
    # nonzero positions. Bound all last bytes explicitly in the other case.
    def simple(x, w):
        return max(min(h.price(q, x, w, k) for k in range(10)) for q in range(1, 10))

    def low(x, w):
        return min(h.price(q, x, w, k) for k in range(10) for q in range(1, 10))

    limits = [-1000, -1000]
    for w in [1, 2, 4]:
        for x in range(256):
            c = low(x, w)
            a = 10 * (w - 1) + simple(x, 1)
            limits[0] = max(limits[0], 4 * (a - c) - 32 * w)
            for carry in range(2):
                count = carry + w - int(x > 0)
                b = 12 * (count // 2) - 11 * carry
                if x:
                    b += simple(x, 1 + (count % 2))
                elif count % 2:
                    b += 11
                limits[1] = max(limits[1], 4 * (b - c) - 15 * w)

    from itertools import product

    for w in [2, 4]:
        for pattern in product([0, 1], repeat=w):
            if not any(pattern[:-1]):
                continue
            u = int.from_bytes(bytes(pattern), "big")
            lower = low(u, w)
            limits[0] = max(limits[0], 4 * (10 * w - lower) - 32 * w)
            for carry in range(2):
                b = -11 * carry
                pending = carry
                for bit in pattern:
                    if pending:
                        b += 19 if bit else 12
                        pending = 0
                    elif bit:
                        b += 10
                    else:
                        pending = 1
                b += 11 * pending
                limits[1] = max(limits[1], 4 * (b - lower) - 15 * w)
    assert limits == [0, 0]
    return limits


def physical_zero(mode, width_cap):
    """Min-plus proof for the actual all-zero terminal, including all end states."""
    states, actions = h.grammar(mode)
    n = len(states)
    infinity = 10**7
    edges = {
        width: [
            [(j, h.price(s[1], 0, width, k)) for k, j in enumerate(row)]
            for s, row in zip(states, actions, strict=True)
        ]
        for width in [1, 2, 4]
        if width <= width_cap
    }
    matrices = [[[0 if i == j else infinity for j in range(n)] for i in range(n)]]
    history = {}
    floors = [0]
    for length in range(1, 151):
        m = [[infinity] * n for _ in range(n)]
        for width, changes in edges.items():
            if length < width:
                continue
            for v, dst in zip(matrices[length - width], m, strict=True):
                for b, allowed in zip(v, changes, strict=True):
                    for j, p in allowed:
                        dst[j] = min(dst[j], b + p)
        floor = min(m[0])
        floors.append(floor)
        matrices.append(m)
        if length < 4:
            continue
        bank = tuple(
            None if x == infinity else x - floor
            for layer in matrices[-4:]
            for row in layer
            for x in row
        )
        if bank in history:
            prev = history[bank]
            gain = floor - floors[prev]
            return {
                "start": prev,
                "length": length - prev,
                "gain": gain,
                "width": width_cap,
                "bits_per_zero": str(Q(gain, length - prev)),
                "floors": floors,
            }
        history[bank] = length
    raise AssertionError("all-zero terminal did not close")


def ceiling(rows, d, den, price, keep, tail):
    """Refuse an incomplete trace, even if its scalar cost already looks periodic."""
    assert rows[-1][0] == "u" and 0 <= rows[-1][-1] < rows[-1][1]
    z, *trace = rows
    assert z[0] == "z" and all(
        r[0] == "u" and r[1] == i for i, r in enumerate(trace[::2])
    )
    assert all(r[0] == "t" and r[1] >= 2 for r in trace[1::2])
    _, last, offset, _, first = rows[-1]
    assert len(trace) == 2 * last + 1 and offset <= trace[2 * first][2]
    return {
        "preview": d,
        "bound": str(Q(price, den)),
        "scale": den,
        "keep": keep,
        "uniform_from": tail,
        "zero_start_period_gain": z[1:],
        "closure": [first, last],
        "offset_size": [r[2:4] for r in trace[::2]],
        "zero_rounds": [r[1] for r in trace[1::2]],
    }


def advice(mode):
    """Minimum worst regret when an adviser knows the rival's first prediction."""
    from itertools import combinations

    states, actions = h.grammar(mode)
    initial = (1, 2) if mode == h.L else (2, 1)
    # No preview. The fourth byte x is disclosed after exactly three decisions.
    bill = {states.index(initial): 0}
    for _ in range(3):
        layer = {}
        for i, p in bill.items():
            for j, t in enumerate(actions[i]):
                layer[t] = min(layer.get(t, 10**9), p + h.price(states[i][1], 0, 1, j))
        bill = layer

    def best(q, x, w):
        return min(h.price(q, x, w, j) for j in range(10))

    alphabet = h.OUTCOMES[mode, 0]
    rows = {
        tuple(
            p + max(best(states[i][1], x, 1) - best(q, x, 4) for x in alphabet)
            for q in range(1, 10)
        )
        for i, p in bill.items()
    }
    survivors = sorted(
        v
        for v in rows
        if not any(
            u != v and all(a <= b for a, b in zip(u, v, strict=True)) for u in rows
        )
    )
    informed = [min(c) for c in zip(*survivors, strict=True)]
    gaps = [
        min(
            max(
                min(column) - best_known
                for column, best_known in zip(
                    zip(*menu, strict=True), informed, strict=True
                )
            )
            for menu in combinations(survivors, budget)
        )
        for budget in range(1, len(survivors) + 1)
    ]
    assert gaps == ([2, 1, 0] if mode == h.L else [1, 0])
    return {
        "start": initial,
        "strategies": survivors,
        "informed": informed,
        "regret": gaps,
    }


def square_policy():
    """Five residue checks at 18/5. Work in fifths of a bit.

    Allow arbitrary fictitious singleton updates for nine. Preserving the
    rival state costs eight on a positive byte and nine on a zero.
    """
    states, actions = h.grammar(h.G)
    n = len(states)
    parity = [q % 2 for i, q in states]
    assert all(parity[actions[s][q]] != parity[s] for s, (_, q) in enumerate(states))
    assert all(states[actions[s][1]][0] == 1 for s in range(n))
    for s, (i, _) in enumerate(states):
        if i == 1:
            assert all(states[actions[s][j]] == (j, 1) for j in [2, 4, 6, 8])

    def extend(v, x, w):
        out = [10**6] * n
        for a, p in enumerate(v):
            for j, b in enumerate(actions[a]):
                out[b] = min(out[b], p + h.price(states[a][1], x, w, j))
            if w == 1:
                out[a] = min(out[a], p + (8 if x else 9))
        if w == 1:
            c = min(v) + 9
            out = [min(c, r) for r in out]
        return out

    def append(v, t, x):
        options = [extend(v[t + 1 - w], x, w) for w in [1, 2, 4] if w <= t + 1]
        if x and t >= 2:
            extra = min(34, 5 + 2 * (256 * x - 23).bit_length()) - 9
            options.append([p + extra for p in v[t - 2]])
        return list(map(min, zip(*options, strict=True)))

    def online(a, t, x, reverse):
        cost = 0
        for k in range(t // 2):
            j = 1 + (k + reverse) % 2
            cost += h.price(states[a][1], 0, 2, j)
            a = actions[a][j]
        # At 87 and above we use the literal. Its cost and effect are
        # independent of x, while the rival's best prices cannot decrease.
        p, _, j = min(
            (h.price(states[a][1], x, 1 + t % 2, j), -int(j > 0 and j % 2 == 0), j)
            for j in (range(10) if x < 87 else [0])
        )
        return cost + p, actions[a][j]

    def potential(a, odd):
        return odd * (-3 if states[a][1] == 1 else 3)

    rivals = []
    for odd in range(2):
        v = [[0 if p == odd else 10**6 for p in parity]]
        for t in range(4):
            v.append(append(v, t, 0))
        rivals.append(v)
    probes = [[-1000] * 5 for _ in range(2)]
    for x in range(1, 88):
        for t in range(5):
            floor = {}
            for i, v in enumerate(rivals):
                ends = append(v, t, x)
                for j in range(2):
                    floor[i, j] = min(
                        c for c, p in zip(ends, parity, strict=True) if p == j
                    )
            for a in range(n):
                for reverse in range(2):
                    u, b = online(a, t, x, reverse)
                    for (i, j), c in floor.items():
                        slack = (
                            5 * (u - c)
                            - 18 * (t + 1)
                            - potential(a, i)
                            + potential(b, j)
                        )
                        probes[reverse][t] = max(probes[reverse][t], slack)
    assert max(probes[0]) <= 0 and max(probes[1]) > 0, probes
    return {
        "preview": 1,
        "scale": 5,
        "bound": "18/5",
        "policy": probes[0],
        "reverse": probes[1],
    }


# Preview, denominator, charge, selection count, first uniform zero length.
TRIALS = {
    h.L: [(0, 8, 58, 0, 1000), (1, 10, 37, 0, 1000)],
    h.G: [(0, 2, 15, 5, 10)],
}


def run(times, inputs):
    h.check()
    D = {}
    with TemporaryDirectory() as tmp:
        binary = h.build(tmp)
        for m, r0, r1 in [(h.L, "201/28", "147/40"), (h.G, "651/88", "27/8")]:
            P = list(cases(m))
            for d, den, price, keep, tail in TRIALS[m]:
                P.append([1, d, 0, 0, den, price, 35, 0, 2500, keep, tail])
            results = h.jobs(binary, m, P)
            data = [law(r) for r in results[:7]]
            assert (data[2]["slope"], data[6]["slope"]) == (r0, r1)
            upper = [
                ceiling(r, *args)
                for r, args in zip(results[7:], TRIALS[m], strict=True)
            ]
            if m == h.G:
                upper.append(square_policy())
            lower = [data[2]["slope"], data[6]["slope"]]
            assert all(
                Q(l) <= Q(u["bound"]) <= cap
                for l, u, cap in zip(lower, upper, [8, Q(15, 4)], strict=True)
            )
            D[str(m)] = {
                "rows": data,
                "fixed": [calibrate(m, w) for w in (0, 1)],
                "physical_zero": [physical_zero(m, w) for w in [1, 2, 4]],
                "advice": advice(m),
                "upper": upper,
            }
    D["simple"] = caps()
    return D

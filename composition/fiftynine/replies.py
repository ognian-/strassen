"""Integer support polygons for a four-date sign experiment."""

from fractions import Fraction as Q
from itertools import pairwise, product

from ..lix_pilot.tetrahedral import grid


def frontier(cases):
    answer = []
    ybest = -1
    for x, y, t in sorted(cases, reverse=True):
        if y <= ybest:
            continue
        ybest = y
        while len(answer) >= 2:
            a, b, _ = answer[-2]
            c, d, _ = answer[-1]
            if (d - b) * (c - x) > (y - d) * (a - c):
                break
            answer.pop()
        answer.append((x, y, t))
    return answer


def update(w, r, s, d):
    v = [p * min(d, r * (5 - j)) for j, p in enumerate(w)]

    def step(v):
        t = 4 * sum(v)
        a = s * (v[0] - v[1])
        b = s * (v[2] - 2 * v[3] + v[4])
        return (t + b, t - b, t + a, t - 2 * a, t + a)

    hit = step(v)
    miss = step([a * d - b for a, b in zip(w, v, strict=True)])
    return miss, hit


def solve(batches, reset="none", power=1, bits=0, restricted=None):
    """A batch of length k is chosen together after observing earlier batches."""
    d, menu = grid(power, bits)
    if restricted:
        menu = restricted
    n = sum(batches)

    def block(w, z, left, tail, schedule):
        if not left:
            return [(sum(w), 0, "+"), (0, sum(z), "-")]
        if not schedule:
            return frontier(
                c
                for plan in product(menu, repeat=tail[0])
                for c in block(w, z, left, tail[1:], plan)
            )
        r = schedule[0]

        def branch(new):
            p, q = w, z
            if new:
                assert sum(p) % 5 == sum(q) % 5 == 0
                p, q = (sum(p) // 5,) * 5, (sum(q) // 5,) * 5
            m, h = update(p, r, 1, d)
            g, k = update(q, r, -1, d)
            a = block(m, g, left - 1, tail, schedule[1:])
            b = block(h, k, left - 1, tail, schedule[1:])
            return [(x + u, y + v, (r, new, f, l)) for x, y, f in a for u, v, l in b]

        if n - left == 2 and reset != "none":
            return frontier(branch(True) + (branch(False) if reset == "choice" else []))
        return frontier(branch(False))

    curve = block((1,) * 5, (1,) * 5, n, batches, ())
    return curve, 5 * (20 * d) ** n


def optimum(curve, d):
    eq = max(x + y for x, y, t in curve)
    for (x, y, t), (a, b, v) in pairwise(curve):
        if x >= y and a <= b:
            r = Q(b - a, x - y + b - a)
            prior = Q(b - y, x - a + b - y)
            return {
                "vertices": len(curve),
                "bayes": Q(eq, 2 * d),
                "guarantee": (x * r + a * (1 - r)) / d,
                "prior": prior,
                "mix": r,
                "trees": [[x, y, t], [a, b, v]],
                "scale": d,
            }
    raise ValueError("no crossing")


def run(times, inputs):
    result = {}
    for b in (
        (4,),
        (3, 1),
        (2, 2),
        (1, 3),
        (2, 1, 1),
        (1, 2, 1),
        (1, 1, 2),
        (1, 1, 1, 1),
    ):
        result["".join(map(str, b))] = optimum(*solve(b))
    for mode in ("planned", "choice"):
        result[mode] = optimum(*solve((1, 1, 1, 1), mode))
    result["paid"] = optimum(*solve((1, 1, 1), "planned"))
    result["two"] = optimum(*solve((1, 1, 1, 1), restricted=(12, 30)))
    result["threshold"] = break_even(result["1111"])
    p0 = result["choice"]["prior"]
    p1 = result["1111"]["prior"]
    q = (p0 + p1) / 2
    fee = result["threshold"]["fee"] / 2
    x, y, a, b, t = paid(q, fee, p0)
    mid = q * x + (1 - q) * y - fee * (p0 * a + (1 - p0) * b)
    assert 2 * mid == result["choice"]["guarantee"] + result["1111"]["guarantee"]
    result["threshold"]["middle"] = [q, fee, p0, mid, [x, y, a, b, t]]
    result["support"] = exposed(result["1111"]["prior"])
    result["equipment"] = equipment(result["4"]["guarantee"])
    return result


def paid(prior, fee, charge_prior=None):
    """Support value with one optional renewal after the second bit."""
    p = prior.numerator
    m = prior.denominator - p

    u = charge_prior or prior
    a = u.numerator
    b = u.denominator - a

    def score(row):
        x, y, c, d, _ = row
        return u.denominator * fee.denominator * (
            p * x + m * y
        ) - prior.denominator * fee.numerator * (a * c + b * d)

    def opt(w, z, n):
        if not n:
            return max([(sum(w), 0, 0, 0, "+"), (0, sum(z), 0, 0, "-")], key=score)
        best = None
        for restart in [False, True] if n == 2 else [False]:
            for x in (0, 12, 15, 20, 30, 60):
                u = (sum(w) // 5,) * 5 if restart else w
                v = (sum(z) // 5,) * 5 if restart else z
                a, b = update(u, x, 1, 60)
                c, d = update(v, x, -1, 60)
                l = opt(a, c, n - 1)
                r = opt(b, d, n - 1)
                t = [l[i] + r[i] for i in range(4)]
                if restart:
                    t[2] = sum(w) * 1200**n
                    t[3] = sum(z) * 1200**n
                t.append((x, restart, l[-1], r[-1]))
                if best is None or score(t) > score(best):
                    best = t
        return best

    row = opt((1,) * 5, (1,) * 5, 4)
    return [Q(x, 5 * 1200**4) for x in row[:4]] + [row[4]]


def break_even(game):
    p = game["prior"]
    fixed = game["guarantee"]
    fee = Q(0)
    steps = []
    while True:
        row = paid(p, fee)
        x, y, c, d, _ = row
        diff = p * x + (1 - p) * y - fixed
        charge = p * c + (1 - p) * d
        steps.append([fee, diff, charge, row])
        if diff == charge * fee:
            return {"fee": fee, "steps": steps}
        assert diff > charge * fee and charge
        fee = diff / charge


def equipment(target):
    result = []
    for power in (1, 2, 4):
        for bits in range(1, 12):
            d, menu = grid(power, bits)
            near = []
            for j in (5, 2):
                near.append(min(menu, key=lambda r: abs(j * r - d)))
            cheap = optimum(
                *solve((1, 1, 1, 1), power=power, bits=bits, restricted=near)
            )
            if cheap["guarantee"] > target:
                break
        while True:
            nxt = optimum(*solve((1, 1, 1, 1), power=power, bits=bits - 1))
            if nxt["guarantee"] <= target:
                break
            bits -= 1
            cheap = nxt
        result.append({"power": power, "bits": bits, "higher": cheap, "lower": nxt})
    return result


def exposed(prior):
    """Minimum/maximum plus score on the Bayes face at every live decision."""
    menu = grid(1, 0)[1]
    p = prior.numerator
    m = prior.denominator - p

    def visit(w, z, n, hist):
        if not n:
            plus = p * sum(w)
            minus = m * sum(z)
            a = sum(w) if plus > minus else 0
            b = sum(w) if plus >= minus else 0
            assert a == b
            return max(plus, minus), a, b, []
        rows = []
        for action in menu:
            l, r = update(w, action, 1, 60), update(z, action, -1, 60)
            a, b = [
                visit(u, v, n - 1, hist + str(i))
                for i, (u, v) in enumerate(zip(l, r, strict=True))
            ]
            rows.append([a[0] + b[0], a[1] + b[1], a[2] + b[2], action, a[3] + b[3]])
        top = max(x[0] for x in rows)
        face = [x for x in rows if x[0] == top]
        lo = min(x[1] for x in face)
        hi = max(x[2] for x in face)
        if lo == hi:
            return top, lo, hi, []
        return (
            top,
            lo,
            hi,
            [[hist, [x[3] for x in face], [[x[1], x[2]] for x in face]]]
            + [v for x in face for v in x[-1]],
        )

    return visit((1,) * 5, (1,) * 5, 4, "")

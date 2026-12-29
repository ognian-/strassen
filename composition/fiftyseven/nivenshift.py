"""Permit a new selector on each tick with the same hidden origin and stride."""

from functools import cache
from itertools import combinations, pairwise, product

from .nivenclock import E, U, base, mirror, mul, representatives

H = U[:4]
A_LIST = [(), *[A for k in range(1, 9) for A in combinations(U, k)]]
FIRST = {A for A, _ in representatives()}
ALL = (1 << 3600) - 1
MARK = sum(
    1 << (120 * s + 30 * i + t)
    for s, t, i in product(range(30), range(30), range(4))
    if mirror(30, s) == mirror(30, t)
)


@cache
def sites(n, origin, R):
    if not R:
        return E
    return mul(sites(n, origin, R[:-1]), base()[n][mirror(30, origin + R[-1])])


@cache
def conflict(j, mask):
    # Simultaneous cyclotomic automorphism reduces g to 1. Reflect the
    # right alternative to choose h from the first four representatives.
    def word(h):
        return tuple(sorted(j * h * a % 30 for a in mask))

    bits = {}
    for i, h in enumerate(H):
        R = word(h)
        for t in range(30):
            v = sites(22, t, R)
            bits[v] = bits.get(v, 0) | 1 << (30 * i + t)
    return sum(bits.get(sites(21, s, word(1)), 0) << (120 * s) for s in range(30))


def bill(marks, steps):
    masks = [p for j, p in steps]
    raw = sum(map(len, masks))
    gates = raw - len(masks)
    changes = sum(a != b for a, b in pairwise(masks))
    return (
        marks + raw,
        gates,
        len(set(masks)),
        changes,
        len(set().union(*masks)),
        marks,
        tuple(steps),
    )


def catalogue(T, loss, upper, max_masks=8):
    # Charge all purchased products. Coordinate sets have one fixed tap
    # at each occupied date, with up to 1+loss chord copies at date zero.
    all_prices = {}
    for price in range(2 + loss, upper + 1):
        for marks in range(loss + 2):
            cap = price - marks
            for count in range(2 + loss, min(T, cap) + 1):
                for dates in combinations(range(1, T + 1), count):

                    def visit(
                        i, left, zero, one, path, dates=dates, count=count, marks=marks
                    ):
                        slots = count - i - 1
                        for mask in A_LIST[1:]:
                            if len(mask) > left - slots:
                                break
                            if not slots and len(mask) != left:
                                continue
                            if not i and mask not in FIRST:
                                continue
                            if len(mask) > max_masks:
                                continue
                            M = conflict(dates[i], mask)
                            u = zero & M
                            v = ((one & M) | (zero & ~M)) if loss else 0
                            # Last slot can add at most one hit.
                            if slots == 1 and loss and u:
                                continue
                            if not slots:
                                if not (u | v):
                                    candidate = bill(marks, (*path, (dates[i], mask)))
                                    key = candidate[:5]
                                    all_prices[key] = min(
                                        candidate, all_prices.get(key, candidate)
                                    )
                                continue
                            visit(
                                i + 1, left - len(mask), u, v, (*path, (dates[i], mask))
                            )

                    visit(
                        0,
                        cap,
                        MARK if marks else ALL,
                        (ALL ^ MARK) if marks == 1 and loss else 0,
                        (),
                    )
        if all_prices:
            assert min(k[0] for k in all_prices) == price
            return sorted(all_prices.values())
    return []


def singletons():
    tests = []
    for j in range(1, 31):
        for x in U:
            M = conflict(j, (x,))
            assert M
            good = [i for i, (t, y, N, _f) in enumerate(tests) if t != j and not M & N]
            for i in good:
                t, y, _N, earlier = tests[i]
                for a in earlier:
                    r, z, G, _ = tests[a]
                    if not M & G:
                        return bill(0, [(r, (z,)), (t, (y,)), (j, (x,))])
            tests.append((j, x, M, good))
    return None


def independent(T):
    # Same stride, fresh translate for every purchased product.
    summaries = []
    for j in range(1, T + 1):
        counts = {}
        for A in sorted(FIRST):
            conflict_set = conflict(j, A)
            possible = [
                h
                for i, h in enumerate(H)
                if any(
                    (conflict_set >> (120 * s + 30 * i)) & ((1 << 30) - 1)
                    for s in range(30)
                )
            ]
            counts[tuple(possible)] = counts.get(tuple(possible), 0) + 1
        summaries.append(sorted(counts.items()))
    return summaries


def run(times, inputs):
    rows = []
    for loss, due in ((0, (4, 4, 2)), (1, (13, 12, 4))):
        for t, price in enumerate(due, 2 + loss):
            p = catalogue(t, loss, price)
            assert p
            rows.append([loss, t, p])
    return {"front": rows, "singleton": singletons(), "resets": independent(30)}

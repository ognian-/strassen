"""Closed calendar witnesses for the 16 physical returns of producer 41."""

from functools import cache

from ..fortyeight.displacement import b, get, wires

ALL = (1 << 16) - 1
JOBS = (48, 49, 64, 65, 66, 67, 54, 55, 56, 57, 68, 69, 70, 71, 72, 73)
PAY = [(i, j) for i in range(16) for j in range(max(0, i - 1), i + 1)]
WINDOWS = ((43, 73), (43, 67), (57, 73))


@cache
def physical():
    name, r, f, k, order, _n, returns, *_ = b.get("boxes")["rows"][41]
    raw = b.circuits()[name]
    base = b.schedule(raw, r, f, k)[0]
    peak = get("returns")["peak"]
    pool = {t: w for t, w, *_ in b.shared(base, returns)["trace"]}
    assert all(peak - w == 2 for t, w in pool.items() if t >= 50)
    assert tuple(abs(v) - 17 for t, v in returns) == JOBS
    return order, raw, base, peak, pool


def actual(positions):
    # Rebuild the program, including the sign of each producer and every output.
    order, raw, base, _peak, pool = physical()
    assert sorted(positions) == list(range(74))
    inv = sorted(range(len(positions)), key=positions.__getitem__)
    ids = {j: j for j in range(17)}

    def read(v):
        return ids[abs(v)] * (1 if v >= 0 else -1)

    ops = []
    for j in inv:
        v = order[j]
        a, c, d = raw["ops"][v - 17]
        ops.append([read(a), c if d else read(c), d])
        ids[v] = len(ops) + 16
    outs = list(map(read, raw["outputs"]))
    seq = wires({"ops": ops, "outputs": outs})
    assert seq == [base[i] for i in inv]
    new = []
    for v in outs:
        new.append([max(new[-1][0] if new else 0, abs(v) - 16), v])
    assert [abs(v) - 17 for t, v in new] == [positions[j] for j in JOBS]
    assert pool == {t: w for t, w, *_ in b.shared(seq, new)["trace"]}
    return new


def cuts(w, r):
    # Each tuple is a necessary bound (a,b,g) at one possible maximum.
    # A branch is feasible iff at most g selected slots belong to [a,b].
    full = w != 2
    if r <= 3:
        for d in range(1 if w == 1 else r + 1):
            good = max(0, r - 1 - d)
            if not full:
                good = min(1, good)
            yield 5 - r + d, 9 + d, 1 + r + good, 67 + d
    elif w == 2 and r == 4:
        yield 5, 9, 4, 63
        yield 2, 9, 6, 64
        for d in range(1, 5):
            yield 1 + d, 9 + d, 5 + (d <= 2), 67 + d
    else:
        yield 0, 15, 16, 0


def layout(w, r, top):
    pos = list(range(74))
    lo, hi = WINDOWS[w]

    def exchange(i, j):
        pos[i], pos[j] = pos[j], pos[i]

    def rotate(i, j):
        # Give job i the highest position, shifting the rest down by one.
        pos[i : j + 1] = [pos[j]] + pos[i:j]

    if r <= 3 or top >= 68:
        rotate(top - r, top)
        if w == 2:
            exchange(57, 57 + r)
        else:
            for j in range(r):
                exchange(58 - r + j, 58 + j)
    elif w == 2 and top in (63, 64):
        for j in range(top - 3, 64):
            exchange(j, j + 4)
        exchange(57, 59)
    elif w == 2:
        # Keep the leading pair fixed, but bring the later block far enough left.
        width = min(r, 7)
        pos[64 - width : 68] = list(range(68 - width, 68)) + list(
            range(64 - width, 68 - width)
        )
    else:
        exchange(49, 52)
        exchange(54, 58)
        for j in range(60, 64):
            exchange(j, j + 4)
    assert all(
        x == i or (lo <= i <= hi and lo <= x <= hi and abs(x - i) <= r)
        for i, x in enumerate(pos)
    )
    return pos


def interval(a, b):
    return (2 << b) - (1 << a)


def families(w, r):
    # Remove (2,1) if it is forced. The other payment for read 1 still counts.
    forced = r < (7 if w == 2 else 4)
    return forced, [[a, b, g, p] for a, b, g, p in cuts(w, r)]


def slot_groups(rules, forced):
    """Enumerate all inclusion-maximal successes and minimal failures."""
    masks = [(interval(a, b), g) for a, b, g, p in rules]
    feasible = [any((q & J).bit_count() <= g for J, g in masks) for q in range(1 << 16)]

    def bits(q):
        while q:
            yield q & -q
            q -= q & -q

    maximal = []
    minimal = []
    for q, val in enumerate(feasible):
        if val and not any(feasible[q | x] for x in bits(ALL ^ q)):
            maximal.append(q)
        if not val and all(feasible[q - x] for x in bits(q)):
            minimal.append(q)
    special = (1 << 15) | 2 * int(forced)
    weights = [3**j for j in range(17)]
    literals = sum(
        weights[(q & ~special).bit_count()] for q, val in enumerate(feasible) if val
    )
    return maximal, minimal, sum(feasible), literals


def schedule(new, forced, q):
    # Earliest deadline matching on every physical tie. Both obligations of
    # a selected slot are requested whenever they are in the residual problem.
    ages = [t - 1 for t, x in new]
    asked = [(i, j) for i, j in PAY if q >> j & 1 and not (forced and (i, j) == (2, 1))]
    ys = [abs(x) - 17 for t, x in new]
    limits = [
        max((ages[i] - 8 for i, v in asked if j == v), default=-1) for j in range(16)
    ]
    order = [-1] * 16
    for t in sorted(set(ages)):
        J = [j for j, v in enumerate(ages) if v == t]
        for j, i in zip(
            sorted(J, key=limits.__getitem__), sorted(J, key=ys.__getitem__)
        ):
            assert ys[i] >= limits[j]
            order[j] = i
    paid = [(i, j) for i, j in PAY if ages[i] - ys[order[j]] > 8]
    assert not set(paid) & set(asked) and ((2, 1) in paid) == forced
    assert {j for i, j in paid if (i, j) != (2, 1)} == {
        j for j in range(16) if not q >> j & 1
    }
    return order, paid

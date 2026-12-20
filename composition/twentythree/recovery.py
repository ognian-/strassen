"""Two labelled grafts with explicit integer left inverses for every slot."""

from collections import Counter
from itertools import product
from math import comb, prod
from random import Random
from time import perf_counter

from ..twentytwo import recovery as old
from ..twentytwo.recovery import TRI, evalrow, w, weight

H = list(product(range(6), repeat=3))
zero = H[0]


def blocks(n):
    if n != 2:
        return old.blocks(n)
    out = []
    for b in old.blocks(2):
        if len(b) == 3:
            out.extend([b[:2], b[2:]])
        else:
            out.append(b)
    return out


def verify_charts(groups):
    # Translate (or reverse) separately inside each known X block by
    # taking finite differences of the desired local polynomial.
    inverse = w.transform(6, 2)
    raw = [(x - 1, y - 1) for x, y in product(range(1, 7), repeat=2)]

    def choose(a, r):
        return comb(a, r) if a >= 0 else (-1) ** r * comb(r - a - 1, r)

    checks = 0
    for group in groups:
        x, y = group[0]
        s = -1 if group[0] > group[-1] else 1
        for i, j in TRI[: len(group)]:
            v = [
                choose(s * (a + 1 - x), i) * choose(s * (b + 1 - y), j) for a, b in raw
            ]
            coeff = [sum(a * b for a, b in zip(row, v)) for row in inverse]
            for (p, q), value in zip(raw, coeff):
                assert not value or p <= i and q <= j
            for a, b in group:
                actual = sum(z * evalrow(r, (a - 1, b - 1)) for z, r in zip(coeff, raw))
                assert actual == evalrow((i, j), (s * (a - x), s * (b - y)))
                checks += 1
    return checks


def chart_checks(n):
    # For the two-letter case use the positive orientation in the reflected
    # pair as well by reversing its two addresses.
    parts = blocks(n)
    if n == 2:
        for i, b in enumerate(parts):
            if len(b) > 1 and b[0] > b[1]:
                parts[i] = b[::-1]
    assert sorted(k for b in parts for k in b) == list(product(range(1, 7), repeat=2))
    return parts, verify_charts(parts)


def keys(shape):
    return list(product(*(range(n) for n in shape)))


def polynomials(shape, cap):
    def join(a, b):
        return w.convolution(a, b)[: cap + 1]

    p, q, r = [[1, n - 1] for n in shape]
    a = join(join(p, q), r)
    assert a == join(p, join(q, r)) == join(join(p, r), q)
    return sum(a)


def inverse(matrix, rows, labels):
    m = len(labels)
    active = [
        [matrix[j][i] for i in labels] + [int(k == j) for k in range(len(matrix))]
        for j in rows
    ]
    chosen = []
    for i in range(m):
        pivot = next(
            (
                (j, k)
                for j in range(i, len(active))
                for k in range(m)
                if k not in chosen and abs(active[j][k]) == 1
            ),
            None,
        )
        if pivot is None:
            return
        j, k = pivot
        chosen.append(k)
        active[i], active[j] = active[j], active[i]
        h = active[i] = [z * active[i][k] for z in active[i]]
        for j, r in enumerate(active):
            if j != i and r[k]:
                active[j] = [p - q * r[k] for p, q in zip(r, h)]
    out = []
    for k in range(m):
        row = [[i, z] for i, z in enumerate(active[chosen.index(k)][m:]) if z]
        assert [sum(z * matrix[i][t] for i, z in row) for t in labels] == [
            int(j == k) for j in range(m)
        ]
        out.append(row)
    return out


def partition(points, matrix, b, s):
    if b in (0, 3):
        return list(range(len(points))) if not b else [0] * len(points), 1
    rows = [i for i, j in enumerate(points) if sum(v != 0 for v in j) <= b]
    cols = [[matrix[i][j] for i in rows] for j in range(len(points))]
    rng = Random(23012)
    order = list(range(len(cols)))
    for trial in range(1, 1001):
        rng.shuffle(order)
        assign = old.colour([cols[j] for j in order], s)["colours"]
        labels = [assign[order.index(j)] for j in range(len(order))]
        if all(
            inverse(matrix, rows, [j for j, h in enumerate(labels) if h == v])
            for v in range(s)
        ):
            return labels, trial
    raise ArithmeticError("No unit-pivot colouring")


def fused(b, points):
    def put(state, h, y, predicate):
        return state, h, y, tuple(j for j, k in enumerate(points) if predicate(k))

    target = sorted(H[1:], key=lambda h: sum(bool(k) for k in h))
    if b == 1:
        for a in range(6):
            yield put(a // 5, (0, 0, a % 5), zero, lambda k: 3 * k[0] + k[1] == a)
        # One wire state suffices for all fifteen unit-level outputs.
        # The fused map selects different source levels by record.
        mode1 = iter(product([0], range(1, 6), range(5)))
        mode2 = iter(product(range(1, 6), [0], range(5)))
        for j, y in enumerate(target[:15]):
            if j < 12:
                for i in range(2):
                    yield put(0, next(mode1), y, lambda k: k[0] == i)
            else:
                for i in range(3):
                    yield put(0, next(mode2), y, lambda k: k[1] == i)
        target = target[15:]
        source = H[1:]
    else:
        for i in range(2):
            yield put(0, (0, i, 0), zero, lambda k: k[0] == i)
        source = H
    for h, y in zip(sorted(source, key=lambda h: h[2] == 5), target):
        yield 1, h, y, tuple(range(len(points)))


def replay(points, matrix, colour, b, joined):
    if joined and b in (1, 2):
        slots = list(fused(b, points))
    else:
        slots = [
            (state, h, h, tuple(j for j, k in enumerate(colour) if k == state))
            for h in H
            for state in range(max(colour) + 1)
        ]
    assert len({(state, h) for state, h, y, subset in slots}) == len(slots)
    table = {}
    bank = []
    used = set()
    scripts = []
    width = terms = live = 0
    # The source and target words retain their canonical addresses.
    for state, h, y, subset in slots:
        bound = b + sum(k != 0 for k in y)
        degree = [sum(weight(TRI[a], k) for a, k in zip(t, h)) for t in points]
        rows = tuple(i for i, d in enumerate(degree) if d <= bound)
        key = (subset, rows)
        if key not in table:
            data = inverse(matrix, rows, subset)
            assert data
            table[key] = len(bank)
            bank.append([subset, rows, data])
        job = table[key]
        scripts.append([state, H.index(h), H.index(y), job])
        for k, r in zip(subset, bank[job][2]):
            assert (k, y) not in used
            used.add((k, y))
            terms += len(r)
            peak = 0
            for i, z in r:
                a = z * 7 ** (bound - degree[i])
                assert isinstance(a, int) and a * 7 ** degree[i] == z * 7**bound
                peak = max(abs(a), peak)
            width = max(width, peak)
            live = max(live, len(r))
    assert len(used) == len(points) * len(H)
    return dict(
        wire=1 + max(r[0] for r in slots),
        terms=terms,
        peak=live,
        maximum=width,
        bank=bank,
        slots=scripts,
        checks=len(used),
    )


def transport(program, points, matrix, counts, b):
    """Pull the schedules back through restriction and the graft transposition."""

    def swap(t):
        i, j, k = t
        return (i, k, j)

    sizes = Counter()
    tally = []
    for dims, count in sorted(counts.items()):
        subset = {
            i for i, v in enumerate(points) if all(j < u for j, u in zip(v, dims))
        }
        assert len(subset) == prod(dims)
        assert all(
            not matrix[r][k]
            for k in subset
            for r in range(len(points))
            if r not in subset
        )
        for labels, rows, inverse in program["bank"]:
            for h, row in zip(labels, inverse):
                if h in subset:
                    assert all(
                        sum(x * matrix[r][k] for r, x in row if r in subset)
                        == int(h == k)
                        for k in labels
                        if k in subset
                    )
        for i in subset:
            sizes[i] += count
        tally.append([dims, count, len(subset) * len(H)])
    output = set()
    raw = set()
    total = 0
    for state, i, j, job in program["slots"]:
        h, y = swap(H[i]), swap(H[j])
        assert (state, h) not in raw
        raw.add((state, h))
        target = b + sum(v != 0 for v in y)
        labels, rows, _ = program["bank"][job]
        assert list(rows) == [
            i
            for i, v in enumerate(points)
            if sum(weight(TRI[d], k) for d, k in zip(swap(v), h)) <= target
        ]
        for k in labels:
            assert (swap(points[k]), y) not in output
            output.add((swap(points[k]), y))
            total += sizes[k]
    assert total == 216**3
    return [total, tally]


def panel(n):
    shape = [2, 3, n]
    parts, checks = zip(*(chart_checks(j) for j in shape))
    multiplicities = Counter(tuple(map(len, p)) for p in product(*parts))
    assert sum(prod(k) * v for k, v in multiplicities.items()) == 36**3
    points = keys(shape)

    def val(t, j):
        return prod(evalrow(TRI[a], TRI[k]) for a, k in zip(t, j))

    matrix = [[val(t, j) for j in points] for t in points]
    swapped = keys([shape[0], shape[2], shape[1]])
    permutation = [swapped.index((a, c, b)) for a, b, c in points]
    assert all(
        matrix[i][j] == val(swapped[permutation[i]], swapped[permutation[j]])
        for i in range(len(points))
        for j in range(len(points))
    )
    records = []
    for b in range(4):
        cap = polynomials(shape, b)
        assert cap == sum(sum(k != 0 for k in t) <= b for t in points)
        demand = prod(shape)
        s = w.ceil_ratio(demand, cap)
        assert (s - 1) * cap < demand <= s * cap
        assignment, trials = partition(points, matrix, b, s)
        sep = replay(points, matrix, assignment, b, False)
        assert sep["wire"] == s
        joint = replay(points, matrix, assignment, b, True) if b in (1, 2) else None
        if joint:
            assert joint["wire"] == 2
        for procedure in (sep, joint):
            if procedure:
                procedure["transport"] = transport(
                    procedure, points, matrix, multiplicities, b
                )
        records.append(
            dict(
                b=b,
                cap=cap,
                demand=demand,
                trial=trials,
                colour=assignment,
                separate=sep,
                fused=joint,
            )
        )
    return dict(
        shape=shape,
        parts=parts,
        checks=checks,
        types=sorted(multiplicities.items()),
        records=records,
        swap=permutation,
        first=[
            [
                m,
                q,
                old.sep_schedule(m, q),
                [
                    old.replay(m, q, b, joined)
                    for b in range(3)
                    for joined in (False, True)
                ],
            ]
            for m, q in ((2, 3), (2, n), (3, n))
        ],
    )


def run(times, inputs):
    result = []
    for n in (5, 6):
        t = perf_counter()
        result.append(panel(n))
        times[str(n)] = perf_counter() - t
    return dict(panels=result)

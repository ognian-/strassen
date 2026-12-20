"""A common integral decoder for unreported block relabellings."""

from itertools import product
from random import Random
from time import perf_counter

from ..fifteen.wires import Colour, colour
from ..twentythree import recovery as old
from ..twentythree.recovery import H, TRI, evalrow, weight, inverse, keys, zero

RECT = ((0, 0), (0, 1), (1, 0), (1, 1))
ROWS = (RECT, TRI, TRI)


def physical(m, n, flip):
    blocks = []
    for a, b in product((1, 3, 5), repeat=2):
        tile = [(a + i, b + j) for i, j in RECT]
        if m == 4:
            blocks.extend([tile, []])
        elif flip:
            blocks.extend([tile[2:], tile[:2]])
        else:
            blocks.extend([tile[:2], tile[2:]])
    second = old.chart_checks(3)[0]
    third = old.chart_checks(n)[0]
    if n == 6:
        third = [q for i in range(4) for q in (third[i * 2], third[i * 2 + 1], [])]
    for axis in (blocks, second, third):
        assert sorted(u for group in axis for u in group) == list(product(range(1, 7), repeat=2))
    return [blocks, second, third]


def charts():
    return [[m, n, f, physical(m, n, f)] for m, f in [(2, 0), (2, 1), (4, 0)] for n in (5, 6)]


def table(shape):
    words = keys(shape)

    def val(v, u):
        p = 1
        for axis, a, b in zip(ROWS, v, u):
            p *= evalrow(axis[a], axis[b])
        return p

    values = [[val(v, u) for u in words] for v in words]
    cost = {
        h: [sum(weight(axis[j], k) for axis, j, k in zip(ROWS, v, h)) for v in words] for h in H
    }
    return words, values, cost


def colours(v, b, s, values, cost):
    if b in (0, 3):
        return list(range(len(v))) if b == 0 else [0] * len(v), 1
    rows = [i for i, d in enumerate(cost[zero]) if d <= b]
    columns = [[values[i][j] for i in rows] for j in range(len(v))]
    visit = list(range(len(v)))
    random = Random(24012)
    for it in range(1, 4001):
        random.shuffle(visit)
        result = colour([columns[j] for j in visit], s)["colours"]
        assignment = [result[visit.index(j)] for j in range(len(v))]
        if all(
            inverse(values, rows, [j for j, k in enumerate(assignment) if k == t]) for t in range(s)
        ):
            return assignment, it
    raise ArithmeticError(("integral colours", len(v), b))


def first_level(words, matrix, cost):
    available = [h for h in H if sum(k != 0 for k in h) <= 1]
    rows = [[i for i, d in enumerate(cost[h]) if d <= 1] for h in available]
    n = len(words)
    cols = [[[matrix[r][i] for r in chosen] for i in range(n)] for chosen in rows]
    rng = Random(24012)
    for trial in range(1, 1001):
        groups = [Colour() for a in available]
        order = list(range(n))
        rng.shuffle(order)
        for k in order:
            pred = {k: None}
            queue = [k]
            for v in queue:
                # The exchange graph has a different matrix for each colour.
                ids = list(range(len(groups)))
                rng.shuffle(ids)
                for j in ids:
                    group = groups[j]
                    if v in group.items:
                        continue
                    circuit = group.insert(v, cols[j][v])
                    if circuit is not None:
                        for a in circuit:
                            if a not in pred:
                                pred[a] = (v, j)
                                queue.append(a)
                        continue
                    affected = set()
                    while pred[v] is not None:
                        old_v = v
                        v, j0 = pred[v]
                        g = groups[j0].items
                        g[g.index(old_v)] = v
                        affected.add(j0)
                    for j0 in affected:
                        g = Colour()
                        for t in groups[j0].items:
                            assert g.insert(t, cols[j0][t]) is None
                        groups[j0] = g
                    break
                else:
                    continue
                break
            else:
                raise ArithmeticError("no colour augmentation")
        if all(not g.items or inverse(matrix, r, g.items) for g, r in zip(groups, rows)):
            result = [
                (0, h, zero, tuple(sorted(g.items))) for h, g in zip(available, groups) if g.items
            ]
            assert sorted(k for _, _, _, q in result for k in q) == list(range(n))
            return result, trial
    raise ArithmeticError("first level integral inverse")


def fused(words, levels):
    slots = levels.copy()

    def pairs(which):
        for state in range(2):
            for h in H:
                if h[which] == 0 and all(
                    val and (k == 1 or val < 5) for k, val in enumerate(h) if k != which
                ):
                    yield state, h

    p, q = pairs(1), pairs(0)
    target = sorted(H[1:], key=lambda h: sum(bool(k) for k in h))
    for j, y in enumerate(target[:15]):
        split = 1 if j < 10 else 0
        for letter in range(3 if split else 4):
            subset = tuple(i for i, v in enumerate(words) if v[split] == letter)
            if subset:
                ell, h = next(p if split else q)
                slots.append((ell, h, y, subset))
    busy = {(ell, h) for ell, h, y, subset in slots}
    free = [(ell, h) for ell in (0, 1) for h in H if h[0] < 5 and h[2] < 5 and (ell, h) not in busy]
    assert len(free) >= 200
    slots.extend((ell, h, y, tuple(range(len(words)))) for (ell, h), y in zip(free, target[15:]))
    return slots


def verify(words, matrix, cost, slots, b, sep):
    cache = {}
    programs = []
    operations = []
    inputSlots = set()
    outputs = set()
    maximum = terms = 0
    position = {h: i for i, h in enumerate(H)}

    def flip(v):
        return (v[0], v[2], v[1])

    for wire, h, y, labels in slots:
        assert (wire, h) not in inputSlots
        inputSlots.add((wire, h))
        threshold = b + sum(k != 0 for k in y)
        # A separate decoder uses the same inverse of the zero-degree rows
        # at every level. The fused one can use all rows affordable here.
        active = tuple(
            i
            for i, t in enumerate(cost[zero] if sep else cost[h])
            if t <= (b if sep else threshold)
        )
        key = (labels, active)
        if key not in cache:
            rows = inverse(matrix, active, labels)
            assert rows
            cache[key] = len(programs)
            programs.append((labels, active, rows))
        code = cache[key]
        if not sep or h == zero:
            operations.append([wire, position[h], position[y], code])
        for a, row in zip(labels, programs[code][2]):
            assert (a, y) not in outputs
            outputs.add((a, y))
            terms += len(row)
            for i, coeff in row:
                d = cost[h][i]
                assert d <= threshold
                scaled = coeff * 7 ** (threshold - d)
                assert scaled * 7**d == coeff * 7**threshold
                maximum = max(maximum, abs(scaled))
    assert len(outputs) == 216 * len(words)
    assert len({(flip(words[a]), flip(y)) for a, y in outputs}) == len(outputs)
    return dict(
        wire=1 + max(t[0] for t in operations),
        programs=programs,
        ops=operations,
        alllevels=sep,
        slots=len(inputSlots),
        terms=terms,
        largest=maximum,
        coefficients=len(outputs),
    )


def plan(m, n):
    shape = (m, 3, n)
    words, matrix, cost = table(shape)
    # Changing the association and permuting the actual factors preserves
    # every address, weight and evaluation. Compare in swapped coordinates.
    for h in H:
        assert cost[h] == [sum(weight(ROWS[j][key[j]], h[j]) for j in (0, 2, 1)) for key in words]
    for i, v in enumerate(words):
        for j, q in enumerate(words):
            a, b, c = [evalrow(ROWS[k][v[k]], ROWS[k][q[k]]) for k in range(3)]
            assert a * (b * c) == (a * c) * b == matrix[i][j]
    out = []
    for b in range(4):
        cap = old.polynomials(shape, b)
        assert cap == sum(d <= b for d in cost[zero])
        s = (len(words) + cap - 1) // cap
        choice, it = colours(words, b, s, matrix, cost)
        slots = [
            (j, h, h, tuple(i for i, t in enumerate(choice) if t == j)) for j in range(s) for h in H
        ]
        result = verify(words, matrix, cost, slots, b, True)
        assert result["wire"] == s
        out.append([cap, it, result])
    levels, it = first_level(words, matrix, cost)
    joint = fused(words, levels)
    allocation = verify(words, matrix, cost, joint, 1, False)
    assert allocation["wire"] == 2
    hist = [v[0] - (out[j - 1][0] if j else 0) for j, v in enumerate(out)]
    return dict(
        shape=shape,
        hist=hist,
        separate=out,
        fused=allocation,
        trials=it,
        separate_prices=[r[-1]["wire"] for r in out],
        fused_prices=[len(words), 2, 2, 1],
    )


def promote(chart, m, n):
    # Each virtual block uses precisely one physical tile chart and the
    # retained letter itself picks the output. The coarse decoder can
    # discard the fine label wherever the whole tile is kept.
    c, r, f, actual = chart
    assert c <= m and r <= n
    virtual = physical(m, n, f if m == 2 else 0)
    local = []
    for axis, (orig, dest) in enumerate(zip(actual, virtual)):
        lookup = []
        for j, group in enumerate(orig):
            k = j
            if axis == 0 and m == 4:
                k -= k % 2
            if axis == 2 and n == 6 and k % 3 == 2:
                k -= 2
            assert set(group) <= set(dest[k])
            lookup.append([k, [dest[k].index(g) for g in group]])
        assert sum(len(v) for k, v in lookup) == 36
        local.append(lookup)
    return local


def translations():
    # Build and independently check the full two-variable finite differences
    # for the new rectangular position. The triangular axes use the prior test.
    raw = keys((6, 6))
    inv = old.w.transform(6, 2)
    checks = 0
    for m in (2, 4):
        for group in physical(m, 6, 0)[0]:
            if not group:
                continue
            base = group[0]
            for i, j in RECT[:m]:
                # i,j <= 1 here.
                values = [(x + 1 - base[0]) ** i * (y + 1 - base[1]) ** j for x, y in raw]
                coeff = [sum(v * w for v, w in zip(row, values)) for row in inv]
                assert all(not c or (p <= i and q <= j) for (p, q), c in zip(raw, coeff))
                for a, (x, y) in enumerate(group):
                    assert sum(
                        z * evalrow(t, (x - 1, y - 1)) for t, z in zip(raw, coeff)
                    ) == evalrow((i, j), RECT[a])
                    checks += 1
    return checks


def run(times, inputs):
    panel = charts()
    blocks = []
    for m, n in product((2, 4), (5, 6)):
        t = perf_counter()
        blocks.append(plan(m, n))
        times[f"{m}/{n}"] = perf_counter() - t
    # No observation distinguishes a simultaneous flip of all first slots.
    # Enumerate even arbitrary unions of observation classes.
    classes = []
    for mask in range(1, 16):
        ids = [j for j in range(6) if mask >> (j if j < 2 else j - 2) & 1]
        q = max(panel[j][1] for j in ids)
        joint = next(i for i, r in enumerate(blocks) if r["shape"] == (4, 3, q))
        restrictions = [promote(panel[j], 4, q) for j in ids]
        # All directions in this union reach exactly the same physical triple
        # of block addresses, possibly from different admissible inputs.
        union = set()
        for j in ids:
            union.update(product(*(axis[0] for axis in panel[j][3])))
        assert len(union) == 12 * q
        classes.append([ids, joint, len(union), restrictions])
    controls = []
    for n in (5, 6):
        prior = old.panel(n)
        assert [p["separate"]["wire"] for p in prior["records"]] == [6 * n, 4, 2, 1]
        controls.append([n, prior["checks"]])
    return dict(
        charts=panel,
        blocks=blocks,
        compatible=classes,
        rectangular_checks=translations(),
        prior=controls,
    )

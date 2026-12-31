"""Exact checks for the Geometry of Context assessment.

From the root use python -B -m composition.context.irreducibility_check.
No campaign executors or archives.
"""

from collections import Counter
from itertools import combinations, permutations, product
from math import comb, factorial, gcd, isqrt, prod
from string import ascii_lowercase

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

from ..fiftynine.middle import diagrams
from ..lvi_pilot.transport import E, mul
from ..residuals import almost, constraints


def snf(m):
    return Counter(abs(int(i)) for i in smith_normal_form(m, domain=sp.ZZ).diagonal())


def mask(a, b, c, d):
    return a * b + a * c * d - a * b * c * d


def chart():
    t, s, h, w = sp.symbols("t s h w")
    u = 1 + t
    q = (1 + u**2 * (u**2 - 1)) ** 2 - 1
    H = sp.sqrt(1 + 4 * q)
    assert q.diff(t).subs(t, 0) == 4
    first = t * s * (2 * H + t * s)
    second = q * h * w * (sp.Rational(4, 5) - h * w / 25)
    for shift in (0, 1):
        x0 = 1 - sp.Rational(shift, 2)
        n = 2 - h + shift * (w / 10 - sp.Rational(1, 2))
        d = h / 20 + sp.Rational(shift, 40)
        y = 5 - w
        row = dict(zip(ascii_lowercase, almost(True), strict=True))
        row.update(
            n=n,
            d=d,
            y=y,
            x=x0 - s,
            s=(1 - x0 + s) / 9,
            v=y - n - 1,
            f=sp.sqrt(32 * (n + 1) ** 2 + 1),
            b=(2 - n) / n**2,
            u=u,
            c=(H - x0) / u + s,
            o=sp.sqrt(4456449),
        )
        expected = {
            4: 2 * (n - 2),
            6: 1 - (x0 - s) ** 2,
            7: 1 - u**2,
            11: -first - second,
            13: 3 * w,
        }
        residuals = constraints([row[i] for i in ascii_lowercase])
        for i, v in enumerate(residuals, 1):
            assert sp.cancel(v - expected.get(i, 0)) == 0, (i, v)
    bits = list(product((0, 1), repeat=4))
    heights = [sp.Rational(1, n) for n in (16, 8, 8, 4)]
    raw = {}
    for key in bits:
        settings = dict(
            zip(
                (t, s, h, w),
                [x * y for x, y in zip(key, heights, strict=True)],
                strict=True,
            )
        )
        raw[key] = -residuals[10].subs(settings)
    alpha = raw[1, 1, 0, 0]
    beta = raw[1, 0, 1, 1]
    assert alpha > 0 and beta > 0
    totals = [[0] * 5 for _ in range(2)]
    for x in bits:
        a, b, c, d = x
        f = mask(*x)
        assert f == int(a and (b or (c and d)))
        assert f == a * (b + c * d - b * c * d)
        y = a * b + c * d
        assert f == a * y - y * (y - 1) // 2
        assert f == int(sum(z == 0 for z in (a, a, b, c * d)) < 2)
        for keep in bits:
            i, j, k, l = [v * m for v, m in zip(x, keep, strict=True)]
            assert sp.expand(raw[i, j, k, l] - alpha * i * j - beta * i * k * l) == 0
            assert (i * j, i * k * l) == (
                a * b * keep[0] * keep[1],
                a * c * d * keep[0] * keep[2] * keep[3],
            )
        r1 = int(a * (b + c * d) > 0)
        r2 = int(b + c * d > 0)
        inc = [f, (a * b + a * c * d), 1 - r1, 2 - r1 - r2, 1 - r2]
        side = totals[sum(x) % 2]
        for j, y in enumerate(inc):
            side[j] += y
    assert totals == [[2, 3, 6, 9, 3], [3, 3, 5, 8, 3]]
    for r in range(4):
        for panel in combinations(range(4), r):
            assert sum((-1) ** sum(x) * prod(x[i] for i in panel) for x in bits) == 0
    assert (
        sp.expand(sum((-1) ** sum(x) * raw[x] ** 2 for x in bits) - 2 * alpha * beta)
        == 0
    )
    crossings = sp.Matrix([[1, 1, 0], [1, 0, 1], [0, -1, -1]])
    assert snf(crossings) == {1: 2, 2: 1}
    assert crossings * sp.Matrix([1, -1, -1]) == sp.Matrix([0, 0, 2])
    assert abs(crossings[:2, :].col_join(sp.Matrix([[1, 0, 0]])).det()) == 1
    print("Jones · both full symbolic charts, 256 returns, parity sums and index 2")


def pop():
    for p in (3, 4):
        sites = set(range(2 * p))
        states = [set(s) for s in combinations(sorted(sites), p)]
        basis = sp.Matrix(
            [
                [
                    (-1) ** sum(b in s for a, b in d)
                    if all((a in s) != (b in s) for a, b in d)
                    else 0
                    for d in diagrams(p)
                ]
                for s in states
            ]
        )
        assert basis.cols == {3: 5, 4: 14}[p]
        data = []
        for j in states:
            order = sorted(sites - j) + sorted(j)
            readings = []
            for s in states:
                x = [1] * (4 - p) + [int(i in s) for i in sorted(j)]
                z = sum(x)
                a, b, c, d = x
                offset = 0
                for pos, i in enumerate(order):
                    if i in s:
                        offset = 3 * offset + 2**pos
                readings.append(
                    [mask(*x), 1 + comb(z, 2) + int(z == 4), offset, a * b, a * c * d]
                )
            target = sp.Matrix([-1, 1, 4 ** (p - 1), 0, 0]) * basis[states.index(j), :]
            assert sp.Matrix(readings).T * basis == target
            data.append([r[1] for r in readings])
        if p == 4:
            repair(sp.Matrix(data), states)
        print(
            f"Population · {len(states)} coordinates against {basis.cols} integral diagrams"
        )


def fitting():
    v = tuple(range(4))
    labels = (*combinations(v, 2), v)
    counts = []
    for k in range(1, 8):
        choices = Counter(
            tuple(c.count(i) for i in v)
            for s in combinations(labels, 8 - k)
            for c in product(*s)
        )
        cuts = [
            (s, max(0, 1 - k + comb(r, 2) + (r == 4)))
            for r in (2, 3, 4)
            for s in combinations(v, r)
        ]
        predicted = {
            e
            for e in product(range(9 - k), repeat=4)
            if sum(e) == 8 - k and all(sum(e[i] for i in s) >= b for s, b in cuts)
        }
        assert predicted == set(choices)
        counts.append(len(choices))
        if k == 1:
            assert sum(choices.values()) == 256
            assert gcd(*choices.values()) == 1
            polar = {n * prod(factorial(i) for i in e) for e, n in choices.items()}
            assert polar == {48, 72, 96, 112} and gcd(*polar) == 8
            assert set(permutations((4, 2, 1, 0))) <= predicted
    assert counts == [68, 68, 52, 35, 20, 10, 4]
    print("Fitting generators ·", counts, "· polarized pairing gcd 8")


def reduced(rows, p):
    # Canonical reduced row space over a prime field.
    basis = {}
    for v in rows:
        v = [int(x) % p for x in v]
        for j, r in sorted(basis.items()):
            if v[j]:
                v = [(a - v[j] * b) % p for a, b in zip(v, r, strict=True)]
        if not any(v):
            continue
        j = next(i for i, x in enumerate(v) if x)
        inv = pow(v[j], -1, p)
        v = [(x * inv) % p for x in v]
        for i, r in basis.items():
            if r[j]:
                basis[i] = [(a - r[j] * b) % p for a, b in zip(r, v, strict=True)]
        basis[j] = v
    return tuple(tuple(r) for i, r in sorted(basis.items()))


def repair(b0, states):
    assert abs(b0.det(method="domain-ge")) == 161 * 31**7 * 7**20
    b2 = b0 + 5 * sp.eye(70) - sp.ones(70)
    panel = [
        states.index({7, c, (c + d) % 7, (c - d) % 7})
        for c in range(7)
        for d in (1, 2, 4)
    ]
    extra = b2[panel, :]
    rows = b0.tolist()
    for p, defect in [(7, 20), (31, 7), (23, 1)]:
        r = reduced(rows, p)
        assert len(r) == 70 - defect
        for i in range(21):
            assert (
                len(
                    reduced(
                        [*r, *extra[:i, :].tolist(), *extra[i + 1 :, :].tolist()], p
                    )
                )
                == 70
            )
    q = 34937 * extra * b0.inv(method="DM")
    assert all(x.is_Integer for x in q)
    assert all(gcd(*map(int, q[:, i])) == 1 for i in range(70))
    print("B0 · rank defects 20/7/1 · 21 extra probes with one loss")


def shell(n, d):
    if d == 0:
        if n == 0:
            yield ()
        return
    for i in range(-isqrt(n), isqrt(n) + 1):
        for v in shell(n - i * i, d - 1):
            yield (i, *v)


def images(table):
    for p in (2, 3, 5, 7, 11):
        counts = []
        for d in (2, 4, 8):
            blocks = Counter()
            sample = {}
            for v in shell(p, d):
                if next(a for a in v if a) < 0:
                    continue
                rows = [
                    [v[k ^ j] * table[k ^ j][j] for k in range(d)] for j in range(d)
                ]
                reps = reduced(rows, p)
                assert len(reps) * 2 == d
                blocks[reps] += 2
                if p == 3 and d == 8:
                    sample[reps] = v
            for (r, x), (s, y) in combinations(sample.items(), 2):
                angle = sum(a * b for a, b in zip(x, y, strict=True))
                assert 8 - len(reduced(r + s, p)) == 2 * int(angle == 0)
            counts.append(len(blocks))
            if p == 5 and d == 8:
                assert Counter(blocks.values()) == {2: 896, 4: 56}
        m = 2 * int(p % 4 == 1)
        assert counts == ([1, 3, 7] if p == 2 else [m, p + 1, 8 * (p**3 + 1) - 28 * m])
        print("Images ·", p, counts)


def clifford():
    # Use the project multiplication table, no preloaded representation.
    table = [[mul(x, y)[i ^ j] for j, y in enumerate(E)] for i, x in enumerate(E)]
    assert {x for r in table for x in r} == {-1, 1}
    ops = [sp.Matrix([mul(x, y) for y in E]).T for x in E]
    for i, a in enumerate(ops):
        for j, b in enumerate(ops):
            assert a.T * b + b.T * a == 2 * int(i == j) * sp.eye(8)
    for n in (0, 2, 4, 6):
        for subset in combinations(range(1, 8), n):
            mon = prod((ops[i] for i in subset), start=sp.eye(8))
            for j in range(1, 8):
                assert ops[j] * mon * ops[j].T == (-1) ** (j in subset) * mon
    vol = prod(ops[4:])
    assert vol == sp.diag(*([1] * 4 + [-1] * 4))
    for i, j in combinations(range(4, 8), 2):
        k, l = sorted(set(range(4, 8)) - {i, j})
        assert -ops[i] * ops[j] * vol == (-1) ** (i + j + 1) * ops[k] * ops[l]
    for bits in product((0, 1), repeat=4):
        active = [1, 2, 3] + [4 + i for i, b in enumerate(bits) if b]
        # Quotient by weighted signed translations using both matrix indices.
        unseen = set(product(range(8), repeat=2))
        good = bad = 0
        while unseen:
            root = unseen.pop()
            signs = {root: 1}
            todo = [root]
            ok = True
            while todo:
                a, b = todo.pop()
                for r in active:
                    target = (a ^ r, b ^ r)
                    y = signs[a, b] * table[r][a] * table[r][b]
                    if target in unseen:
                        unseen.remove(target)
                        signs[target] = y
                        todo.append(target)
                    ok &= signs[target] == y
            good += ok
            bad += int(not ok)
        z = 4 - sum(bits)
        assert good == 1 + comb(z, 2) + int(z == 4)
        assert good + bad == 8 + 8 * int(z == 4)
    print("Clifford · 64 characters, star and all 16 signed activity graphs")
    rotors(ops[4:])
    images(table)


def rotors(ops):
    pairs = list(combinations(range(4), 2))
    basis = sp.eye(4)
    for i, j in pairs:
        J = ops[i] * ops[j]
        for k, l in pairs:
            if len({i, j, k, l}) != 3:
                continue
            K = ops[k] * ops[l]
            assert J * K == -K * J
            for b in (0, 4):
                d = (i + 4) ^ (j + 4)
                e = (k + 4) ^ (l + 4)
                order = [b, b ^ d, b ^ e, b ^ d ^ e]
                for theta in (1, 2):
                    weights = []
                    for op, r in ((J, 1), (K, 2)):
                        mat = (
                            sp.diag(1, -1, -1, theta)
                            * op[order, order]
                            * sp.diag(1, 1, 1, theta)
                        )
                        assert mat == mat.T
                        a, c = -mat[0, r], -mat[3 - r, 3]
                        weights.extend([a, c])
                        u = basis[:, 0] - basis[:, r]
                        v = basis[:, 3 - r] - basis[:, 3]
                        mat -= sp.diag(*list(mat * sp.ones(4, 1)))
                        z = a * u + c * v
                        assert (a + c) * mat == z * z.T + a * c * (u - v) * (u - v).T
                        if theta == 2:
                            assert a + c != 0
                    a, c, f, g = weights
                    if theta == 1:
                        assert a * c * f * g == -1 and ((a + c == 0) != (f + g == 0))
    print(
        "Rotors · shared rational dyads and exceptional signs on all nonpartner pairs"
    )


def cycles(edges, reverse=False):
    # Return the non-tree edge indices and a fundamental cycle basis.
    vertices = sorted({x for edge in edges for x in edge})
    bd = sp.zeros(len(vertices) - 1, len(edges))
    for j, (u, v) in enumerate(edges):
        for x, s in ((u, -1), (v, 1)):
            if x != vertices[-1]:
                bd[vertices.index(x), j] = s
    order = list(range(len(edges)))[:: (-1 if reverse else 1)]
    tree = [order[i] for i in bd[:, order].rref()[1]]
    assert len(tree) == len(vertices) - 1
    rest = sorted(set(order) - set(tree))
    mat = sp.zeros(len(edges), len(rest))
    fill = -bd[:, tree].inv(method="DM") * bd[:, rest]
    for i, j in enumerate(tree):
        mat[j, :] = fill[i, :]
    for i, j in enumerate(rest):
        mat[j, i] = 1
    assert bd * mat == sp.zeros(bd.rows, mat.cols)
    return rest, mat


def parity(order):
    return (-1) ** sum(a > b for a, b in combinations(order, 2))


def links():
    v = tuple(range(4))
    signs = (-1, 1)
    pairs = list(combinations(v, 2))
    le = [((i, a), (j, b)) for i, j in pairs for a, b in product(signs, repeat=2)]
    qe = [(x, x | (1 << i)) for x in range(16) for i in v if not x >> i & 1]

    def sign(x, i):
        return 2 * ((x >> i) & 1) - 1

    def edge(i, j, a, b):
        return le.index(((i, a), (j, b)))

    # Cube homotopy to all negative, by sweeping one coordinate at a time.
    pairing = sp.zeros(24, 32)
    for col, (x, y) in enumerate(qe):
        j = (y - x).bit_length() - 1
        for i in v:
            if i == j:
                break
            if sign(x, i) > 0:
                k, l = sorted(set(v) - {i, j})
                a, b = sign(x, k), sign(x, l)
                pairing[edge(k, l, a, b), col] += a * b * parity((k, l, i, j))
                x -= 1 << i
    ls = sp.zeros(24, 17)
    for r, ((i, a), (j, b)) in enumerate(le):
        for c, (m, n) in enumerate(combinations(v[1:], 2)):
            ls[r, c] = int((i, j) in ((0, m), (m, n))) - int((i, j) == (0, n))
        for t in (i, j):
            ref, *others = sorted(set(v) - {t})
            for l, w in enumerate(others):
                ls[r, 3 + 2 * t + l] = (a if t == i else -b) * (
                    int(w in (i, j)) - int(ref in (i, j))
                )
        ls[r, 11 + pairs.index((i, j))] = a * b
    labels = [(s, j) for n in (2, 3, 4) for s in combinations(v, n) for j in s[1:]]
    qs = sp.zeros(32, 17)
    gates = sp.zeros(17, 32)
    for r, (x, y) in enumerate(qe):
        i = (y - x).bit_length() - 1
        for c, (s, j) in enumerate(labels):
            qs[r, c] = (int(i == j) - int(i == s[0])) * prod(
                sign(x, h) for h in s if h != i
            )
            gates[c, r] = int(i == j and all(sign(y, h) > 0 for h in s))
    for reverse in (True, False):
        lidx, lbas = cycles(le, reverse)
        qidx, qbas = cycles(qe, reverse)
        assert abs((lbas.T * pairing * qbas).det()) == 1
        assert abs((gates * qbas).det()) == 1
        for idx, bas, separated, expected in [
            (lidx, lbas, ls, {1: 6, 2: 8, 4: 3}),
            (qidx, qbas, qs, {1: 3, 2: 8, 4: 6}),
        ]:
            assert bas * separated[idx, :] == separated
            assert snf(separated[idx, :]) == expected
    m = ls.T * pairing * qs
    assert m.T * m == 16 * sp.eye(17)
    assert Counter(m) == {0: 272, 4: 10, -4: 7}
    print("Link · two trees, unimodular full pairing and gates, 17 restricted fours")


def triality():
    u = sp.Matrix([1, -1, -1, -1])
    z = (sp.eye(4) - u * u.T / 2) * sp.diag(1, 1, 1, -1)
    assert z**3 == sp.eye(4)
    roots = [r for r in product((-1, 0, 1), repeat=4) if sum(i * i for i in r) == 2]
    frame = [tuple(2 * s * sp.eye(4)[:, i]) for i in range(4) for s in (-1, 1)]
    frame += list(product((-1, 1), repeat=4))

    def move(x):
        return tuple(z * sp.Matrix(x))

    projection = Counter(
        tuple(i + j + k for i, j, k in zip(r, move(r), move(move(r)), strict=True))
        for r in roots
    )
    assert Counter(projection.values()) == {1: 6, 3: 6}
    for r, count in projection.items():
        assert r[3] == 0 and r[0] == r[1] + r[2]
        assert count * sum(i * i for i in r) == 18
    assert sum(move(r) == r for r in roots) == 6
    edges = [
        (a, b)
        for a in frame
        for b in roots
        if sum(i * j for i, j in zip(a, b, strict=True)) == 2
    ]
    idx, bas = cycles(edges)
    assert len(idx) == 97 and len(edges) == 144
    rotated = [edges.index((move(a), move(b))) for a, b in edges]
    m = bas[[rotated[j] for j in idx], :]
    assert m**3 == sp.eye(97) and m.trace() == -5
    assert len(reduced((m - sp.eye(97)).tolist(), 3)) == 63
    print("Triality · 97 cycles, trace -5, five lost ternary directions")


def square_roles():
    # Role order matters. Each 4-subset occurs once, in lexicographic support order.
    return """
2013 2014 5012 0216 0217 3401 1035 1036 3701 5401
0146 0147 0156 0157 7601 4203 5203 0236 2037 5402
0246 2047 0256 0257 2067 5304 4306 3407 5306 3507
6703 5406 4507 6047 7605 3412 5312 2136 1237 5412
2146 2147 1256 2157 7612 5314 3416 3417 5316 1735
7613 4516 4517 6714 6715 3524 3426 3427 5326 3527
7623 5426 5427 6724 7625 3456 5437 4367 5367 6745
""".split()  # noqa: SIM905


def square_panels():
    words = square_roles()
    subsets = ["".join(s) for s in combinations("01234567", 4)]
    assert ["".join(sorted(t)) for t in words] == subsets
    a = sp.Matrix([[mask(*(int(i in s) for i in t)) for s in subsets] for t in words])
    j = words.index("6047")
    assert set(a * sp.ones(70, 1)) == {19}
    assert a.det(method="domain-ge") == 19
    b = a.copy()
    for i, s in enumerate(subsets):
        z = len(set(s) & set("0467"))
        b[j, i] = 1 + comb(z, 2) + int(z == 4)
    assert sum(b[j, :]) == 161
    assert b.det(method="domain-ge") == -1
    inv = b.inv(method="DM")
    assert b * inv == sp.eye(70) and all(t.is_Integer for t in inv)
    assert max(map(abs, inv)) == 76321 and sum(map(abs, inv)) == 18792208
    assert max(sum(map(abs, inv[i, :])) for i in range(70)) == 1604597
    assert (a[j, :] * inv[:, j])[0] == -19
    before = b.copy()
    for token in ("4305", "4315"):
        i = subsets.index("".join(sorted(token)))
        for col, state in enumerate(subsets):
            before[i, col] = mask(*(int(label in state) for label in token))
    assert before.det(method="domain-ge") == -1
    assert max(map(abs, before.inv(method="DM"))) == 8087139
    before[j, :] = a[j, :]
    assert before.det(method="domain-ge") == 19
    print("Jones 6047 to octonion 0467 · det 19 to -1 · inverse peak 76321")


def apertures():
    # Exact rational test rotations without repeated endpoints over this horizon.
    half = sp.Rational(1, 2)
    for num in (5, 13, 31, 43, 50):
        a = sp.Rational(num, 101)
        b = half - a
        for r in range(1, 13):
            cuts = sorted({(h - j * a) % 1 for h in (0, half) for j in range(r + 1)})
            histories = Counter()
            for l, u in zip(cuts, cuts[1:] + [1], strict=True):
                x = (l + u) / 2
                flags = tuple(int(bool((x + i * a) % 1 < half)) for i in range(r + 1))
                summaries = tuple(flags[i] + flags[i + 1] for i in range(r))
                histories[summaries] += u - l
            assert len(cuts) == 2 * (r + 1)
            assert len(histories) == len(cuts) - int(bool(r * b < half))
            assert histories[(1,) * r] == max(1 - 2 * r * b, 0)
            assert sum(m * (1, 2, 8)[s[0]] for s, m in histories.items()) == 2 + 5 * b
    print("Apertures · 60 finite interval partitions, ambiguity and mean dimension")


if __name__ == "__main__":
    chart()
    pop()
    square_panels()
    fitting()
    clifford()
    links()
    triality()
    apertures()

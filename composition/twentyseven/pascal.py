"""A common pair-and-current basis across equality strata."""

import json
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, product
from math import comb, prod
from time import perf_counter

from ..twentysix import chiral
from ..twentysix import pascal as old
from .common import XXV, get

ORDERS = old.ORDERS
PAIRS = old.PAIRS
det = old.chiral.determinant
D = chiral.old.D


@cache
def prefixes():
    return tuple(
        w
        for w in product(range(4), repeat=4)
        if tuple(dict.fromkeys(w)) == tuple(range(len(set(w))))
    )


def symbols(w):
    return tuple(w.count(j) for j in range(len(set(w))))


def score(mu, order, w):
    n = [mu[u] for u in order]
    b = symbols(w)
    return prod(sum(n[i:]) for i in range(2, len(b))) * prod(
        n[i] - t for i, k in enumerate(b) for t in range(1, k)
    )


@cache
def ctable(D, pos, perm):
    return tuple(
        tuple(chiral.row(D, tuple(perm[p[i]] for i in w), pos)[2] for p in ORDERS)
        for w in prefixes()
    )


@cache
def tab(mu):
    return tuple(tuple(score(mu, p, w) for p in ORDERS) for w in prefixes())


def current(mu, D=D, pos=2, perm=tuple(range(4))):
    a = ctable(D, pos, perm)
    assert not any(a[0])
    return [sum(x * y for x, y in zip(c, h)) for c, h in zip(zip(*a), zip(*tab(mu)))]


@cache
def base(mu):
    return old.reduced(mu)


def table(cells, mu, spec=None):
    t = base(mu)
    return [t[i][j] for i, j in cells] + [current(mu, **(spec or {}))]


def args(data, order):
    i, j, k, last = data
    v = (i + 1, i + 1 + j, i + 1 + j + k, i + 1 + j + k + last)
    return tuple(v[t] for t in order)


def points(n):
    for i in range(n + 1):
        for j in range(n + 1 - i):
            for k in range(n + 1 - i - j):
                for last in range(n + 1 - i - j - k):
                    yield i, j, k, last


def signed_coefficients(C, cap, native):
    from pathlib import Path
    from shutil import which
    from subprocess import check_output, run
    from tempfile import TemporaryDirectory

    if native and which("g++"):
        with TemporaryDirectory() as d:
            src = Path(old.__file__).with_suffix(".cpp").read_text()
            assert (
                "0 <= v && v < 1000000" in src
                and max(abs(w) for A in C for row in A for w in row) <= 100000
            )
            src = src.replace(
                "0 <= v && v < 1000000", "-1000000000 < v && v < 1000000000"
            )
            cpp = Path(d) / "signed.cpp"
            path = cpp.with_suffix("")
            cpp.write_text(src)
            if (
                run(
                    ["g++", "-O3", "-std=c++20", cpp, "-lgmp", "-o", path],
                    capture_output=True,
                ).returncode
                == 0
            ):
                data = (
                    str(cap)
                    + "\n"
                    + "\n".join(" ".join(map(str, row)) for a in C for row in a)
                )
                out = check_output([path], text=True, input=data)
                return dict(zip(points(cap), map(int, out.split()), strict=True))
    return old.evaluate(C, cap, points, False)


def evaluate(cells, order, cap, spec=None, native=True):
    pairs = list(combinations_with_replacement(range(4), 2))
    A = [
        table(cells, args([p.count(i) for i in range(4)], order), spec)
        for p in [(), (0,), (1,), (2,), (3,), *pairs]
    ]
    C = []
    for row in zip(*A):
        t = []
        for z in zip(*row):
            t.append(
                [
                    z[0],
                    *(w - z[0] for w in z[1:5]),
                    *(
                        z[t + 5] - z[i + 1] - z[j + 1] + z[0]
                        for t, (i, j) in enumerate(pairs)
                    ),
                ]
            )
        C.append(t)
    coeff = signed_coefficients(C, cap, native)
    for p in list(points(min(cap, 3))) + [
        z for z in ((1, 2, 3, 4), (8, 9, 10, 11)) if sum(z) <= cap
    ]:
        assert coeff[p] == det(table(cells, args(p, order), spec))
    for i in range(4):
        for p in points(cap):
            if p[i]:
                continue
            n = cap - sum(p)
            arr = [p[:i] + (t,) + p[i + 1 :] for t in range(n + 1)]
            vals = [coeff[u] for u in arr]
            for u in arr:
                coeff[u] = vals[0]
                vals = [y - x for x, y in zip(vals, vals[1:])]
    stats = Counter((x > 0) - (x < 0) for x in coeff.values())
    sign = coeff[0, 0, 0, 0]
    bad = [(p, v) for p, v in coeff.items() if v * sign < 0]
    profile = [[] for _ in range(cap + 1)]
    for p, v in coeff.items():
        profile[sum(p)].append(v)
    record = [[len(z), min(z), max(z), z.count(0), sum(z)] for z in profile]
    if cap == 48:
        for p in ((19, 7, 11, 13), (52, 59, 61, 73), (87, 0, 45, 91)):
            bins = [[comb(a, i) for i in range(cap + 1)] for a in p]
            t = sum(
                z * bins[0][i] * bins[1][j] * bins[2][k] * bins[3][last]
                for (i, j, k, last), z in coeff.items()
            )
            assert t == det(table(cells, args(p, order), spec))
    return dict(
        order=order,
        counts=sorted(stats.items()),
        top=sign,
        first=bad[:3],
        profile=record,
    )


CELLS = [
    (0, 4),
    (0, 6),
    (0, 9),
    (0, 11),
    (1, 8),
    (1, 14),
    (1, 2),
    (1, 7),
    (2, 11),
    (2, 4),
    (2, 2),
    (3, 6),
    (3, 13),
    (3, 11),
    (3, 3),
    (4, 14),
    (4, 2),
    (4, 11),
    (4, 9),
    (5, 1),
    (5, 8),
    (5, 4),
    (5, 2),
]
ORDER = ORDERS[4]
PERM = ORDERS[5]
SPEC = dict(perm=PERM)


def unit():
    return [
        [int(4 * p[PAIRS[g][0]] + p[PAIRS[g][1]] == h) for p in ORDERS]
        for g, h in CELLS
    ] + [[chiral.row(D, tuple(PERM[t] for t in p), 2)[2] for p in ORDERS]]


def scan():
    M = unit()
    P = old.old.old.reduction(list(zip(*M)))
    assert len(P) == 24
    result = []
    for sign, pos, q in product((1, -1), range(-1, 5), ORDERS):
        marker = chiral.old.D if sign == 1 else chiral.old.SIGNED
        w = [chiral.row(marker, tuple(q[t] for t in p), pos)[2] for p in ORDERS]
        a = old.old.old.recover(P, w)
        result.append([sign, pos, q, [i for i, v in enumerate(a) if v == 0]])
    return result


def raw(mu):
    # Sum the actual four-position scalar over all completions of each order.
    _, _, pairs, _ = old.old.scalar_rows(mu)
    rows = [pairs[g][i] for g, i in CELLS]
    probe = ctable(D, 2, PERM)
    from functools import cache

    total = []
    for h, p in enumerate(ORDERS):
        seq = tuple(mu[t] for t in p)

        @cache
        def completions(u):
            if u == seq:
                return 1
            z = 0
            for i, v in enumerate(u):
                if v < seq[i]:
                    z += completions(u[:i] + (v + 1,) + u[i + 1 :])
                if not v:
                    break
            return z

        z = 0
        for i, w in enumerate(prefixes()):
            q = tuple(w.count(t) for t in range(4))
            if all(a <= b for a, b in zip(q, seq)):
                z += probe[i][h] * completions(q)
        total.append(z)
    return rows + [total]


def audit(mu, cases):
    total = old.old.scalar_rows(mu)[0]
    s = sum(mu)
    A = raw(mu)
    W = table(CELLS, mu, SPEC)
    if s == 4:
        assert A == unit()
    for x, y in zip(A, W):
        assert [v * (s - 1) * (s - 2) * (s - 3) for v in x] == [
            v * c * (s - mu[p[0]]) for v, c, p in zip(y, total, ORDERS)
        ]
    piv = old.old.old.reduction(A)
    assert len(piv) == 24
    width = []
    erased = [0] * 25
    for values in cases:
        out = [sum(a * b for a, b in zip(row, values)) for row in A]
        assert old.old.old.recover(piv, out) == values
        check = sum(out)
        width.append([abs(out[-1]).bit_length() + 1, abs(check).bit_length() + 1])
        for h in range(25):
            received = out[:h] + out[h + 1 :] if h < 24 else out
            recovered = (
                received[:h] + [check - sum(received)] + received[h:]
                if h < 24
                else received
            )
            assert recovered == out
            erased[h] += 1
    return dict(mu=mu, det=det(A), reduced=det(W), widths=width, deleted=erased)


def obstruction(scans):
    from math import gcd, lcm

    failed = min(scans, key=lambda t: len(t[-1]))
    M = unit()
    j = failed[-1][0]
    piv = old.old.old.reduction(M)
    v = old.old.old.recover(piv, [int(i == j) for i in range(24)])
    q = lcm(*(x.denominator for x in v))
    z = [int(x * q) for x in v]
    v = [t // gcd(*z) for t in z]
    hits = []
    for sign, pos, q, zeros in scans:
        marker = D if sign == 1 else chiral.old.SIGNED
        w = [chiral.row(marker, tuple(q[t] for t in p), pos)[2] for p in ORDERS]
        a = sum(x * y for x, y in zip(v, w))
        assert bool(a) == (j not in zeros)
        if a:
            hits.append([4 + (pos >= 0), sign, pos, q, a])
    assert [i for i, row in enumerate(M) if sum(x * y for x, y in zip(row, v))] == [j]
    return dict(best=failed, kernel=v, positions=hits)


PATH = (
    17,
    16,
    22,
    23,
    18,
    19,
    13,
    12,
    2,
    4,
    10,
    7,
    1,
    15,
    21,
    0,
    5,
    3,
    9,
    11,
    6,
    8,
    14,
    20,
)


def path_cells():
    assert sorted(PATH) == list(range(24))
    out = []
    for i, j in zip(PATH, PATH[1:]):
        p, q = ORDERS[i], ORDERS[j]
        a, b = [t for t in range(4) if p[t] == q[t]]
        out.append((PAIRS.index((a, b)), 4 * p[a] + p[b]))
    return out


def native_rows(mu):
    return table(path_cells(), mu, SPEC) + [current(mu, D, 2, ORDERS[3])]


def minors(mu):
    M = native_rows(mu)
    return [det(M[:i] + M[i + 1 :]) for i in range(25)]


def native(before):
    # Post hoc path design, checked independently of its discovery procedure.
    raw = native_rows((1, 1, 1, 1))
    signs = chiral.old.pascal.SIGNS
    a, b = raw[-2:]
    u, v = [sum(x * y for x, y in zip(z, signs)) for z in (a, b)]
    assert u * v
    total = 0
    prefixes = []
    for i in PATH:
        total += signs[i] * (u * b[i] - v * a[i])
        prefixes.append(total)
    assert not total and all(prefixes[:-1])
    samples = []
    for t in before["checks"]:
        mu = tuple(t["mu"][i] for i in ORDER)
        m = minors(mu)
        assert all(m)
        samples.append([mu, m])
    vals = [minors((m,) * 4) for m in range(1, 69)]
    held = minors((179,) * 4)
    profile = []
    for i, col in enumerate(zip(*vals)):
        assert all(col)
        for start in range(1, 21):
            c = old.differences(col[start - 1 : start + 48])
            if all(x * c[0] >= 0 for x in c):
                break
        else:
            raise AssertionError
        assert sum(x * comb(179 - start, t) for t, x in enumerate(c)) == held[i]
        profile.append([start, list(col[: start - 1]), c])
    return dict(
        path=PATH,
        cells=path_cells(),
        letters=[PERM, ORDERS[3]],
        gaps=[u, v],
        prefixes=prefixes,
        certificates=profile,
        sample=samples,
    )


def run(times, inputs):
    t = perf_counter()
    before = get("pascal")
    assert json.loads(json.dumps(old.run({}, inputs))) == before
    times["controls"] = perf_counter() - t
    start = perf_counter()
    cases = [row["delta"] for row in get("pascal", XXV)["controls"]]
    tests = [audit(tuple(r["mu"][i] for i in ORDER), cases) for r in before["checks"]]
    assert len(cases) == 38
    scans = scan()
    failure = obstruction(scans)
    assert min(len(x[-1]) for x in scans) == 4
    times["erasure"] = perf_counter() - start
    start = perf_counter()
    cert = evaluate(CELLS, ORDER, 48, SPEC)
    assert not cert["first"] and cert["top"] != 0
    times["interpolation"] = perf_counter() - start
    start = perf_counter()
    extra = native(before)
    times["native"] = perf_counter() - start
    return dict(
        cells=CELLS,
        order=ORDER,
        letters=PERM,
        checks=tests,
        current=scans,
        failure=failure,
        certificate=cert,
        native=extra,
    )

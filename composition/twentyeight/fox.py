"""Signed six-mode measurements with an unknown corrupted reading."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentyseven import fox as x
from .common import HERE, XXV, get

P = 1009


def bank():
    prev = get("fox")
    e = [int(j == x.KEY) for j in range(21)]
    return x.f.BASE + [e] + [x.row(*item["pair"]) for item in prev["success"]]


def images(planes):
    out = []
    rows = bank()
    for plane in planes:
        acts = []
        for v in plane:
            cols = []
            for j in range(6):
                basis = [
                    v[a - 1] if b - 1 == j else v[b - 1] if a - 1 == j else 0
                    for a, b in x.f.MONOMIALS
                ]
                cols.append([x.x.dot(h, basis) for h in rows])
            assert [v[:13] for v in cols] == x.old.f.image(v)
            acts.append(cols)
        out.append(acts)
    return out


def payload(t):
    return " ".join(str(y % P) for a in t for b in a for c in b for y in c)


# The two omitted old readings leave one nonzero diagonal form
# e_j^2-d e_i^2. The omitted labels and vectors are zero based.
DIAGONALS = {
    (0, 1): (0, 3, 8),
    (8, 9): (0, 3, 2),
    (0, 9): (0, 1, -2),
    (1, 8): (1, 3, -2),
}


def form(i, j, d):
    return [int(a == b == j + 1) - d * int(a == b == i + 1) for a, b in x.f.MONOMIALS]


def sign(a, b, d):
    # Sign of a + b sqrt(d) in the positive real embedding.
    assert d in [2, 8]
    if b < 0:
        return -sign(-a, -b, d)
    return int(bool(a or b)) if a >= 0 else (1 if b * b * d > a * a else -1)


def all_signs(z, d):
    return [sign(a, b, d) for a, b in z]


def scale(z, h):
    return [(a * h, b * h) for a, b in z]


def add(u, v):
    return [(a + c, b + e) for (a, b), (c, e) in zip(u, v, strict=True)]


def product(u, v, d):
    out = []
    for a, b in x.f.MONOMIALS:
        val = s = 0
        for i, j in {(a - 1, b - 1), (b - 1, a - 1)}:
            t, ell = u[i]
            w, c = v[j]
            val += t * w + d * ell * c
            s += t * c + w * ell
        out.append((val, s))
    return out


def projections(hi, hj, omitted, bank0):
    i, j, d = DIAGONALS[omitted]
    T = list(map(list, zip(*(hi + hj))))
    den, B = x.x.eliminate(T, list(range(6)))
    assert den > 0 and x.old.comb(B, T) == [
        [den * int(a == b) for b in range(6)] for a in range(6)
    ]
    sub = []
    for start, h in [(0, hi), (3, hj)]:
        pair = [x.old.mv([r[k] for r in B[start : start + 3]], h) for k in (j, i)]
        # In particular the two conjugate projective points are distinct
        # on both factors, even when there is no real embedding.
        assert any(a * e != b * c for (a, b), (c, e) in combinations(zip(*pair), 2))
        sub.append(list(zip(*pair)))
    z = add(*sub)
    assert z == [(int(k == j) * den, int(k == i) * den) for k in range(6)]
    diag = form(i, j, d)
    diff = [x.x.dot(h, diag) for h in bank0]
    assert tuple(k for k, v in enumerate(diff) if v) == omitted
    real = []
    for orient in [1, -1]:
        a, b = [[(c, orient * e) for c, e in w] for w in sub]
        bar = [(c, -orient * e) for c, e in z]
        assert product(add(a, b), bar, d) == [(den**2 * q, 0) for q in diag]
        if d < 0:
            continue
        L, R = all_signs(a, d), all_signs(b, d)
        item = dict(orient=orient, left=L, right=R)
        if len(set(L)) == len(set(R)) == 1:
            t, h = L[0], R[0]
            assert t * h != 0
            u, w = scale(a, t), scale(b, h)
            v, r = scale(bar, t), scale(bar, -h)
            k = 1
            while (
                min(
                    all_signs(add(v, scale(w, k)), d)
                    + all_signs(add(r, scale(u, k)), d)
                )
                <= 0
            ):
                k *= 2
            v, r = add(v, scale(w, k)), add(r, scale(u, k))
            assert min(all_signs(u + w + v + r, d)) > 0
            assert add(product(u, v, d), scale(product(w, r, d), -1)) == [
                (den**2 * q, 0) for q in diag
            ]
            item.update(shift=k, positive=[u, v, w, r])
        real.append(item)
    return dict(
        omitted=omitted,
        d=d,
        form=diag,
        changes=diff,
        denominator=den,
        directions=sub,
        real=real,
    )


def self_check(data):
    out = []
    for i, plane in enumerate(data):
        rows = [r for group in plane for r in group]
        for pair in combinations(range(18), 2):
            mat = [[v for j, v in enumerate(r) if j not in pair] for r in rows]
            rank = x.old.f.rank(mat, P)
            assert rank == 15
            out.append([i, *pair, rank])
    return out


def run(times, inputs):
    started = perf_counter()
    prev = get("fox")
    assert (
        len(prev["collisions"]) == 375
        and len(prev["disjoint"]) == 2
        and prev["legacy"] == [20, 94]
    )
    measures = bank()
    assert x.old.f.rank(measures, P) == 18
    assert all(x.old.f.rank(measures[: 13 + r], P) == 13 + r for r in range(6))
    assert all(x.old.f.rank(measures[:14] + [q], P) == 15 for q in measures[14:])
    planes = [q["plane"] for q in get("fox", XXV)["planes"]]
    data = images(planes)
    same = self_check(data)
    assert all(x.old.f.rank(a + b, P) == 6 for a, b in combinations(planes, 2))
    times["same"] = perf_counter() - started
    started = perf_counter()
    with TemporaryDirectory(prefix="xxviii-math-") as tmp:
        exe = Path(tmp) / "fox"
        check_output(
            ["g++", "-std=c++17", "-O3", "-march=native", HERE / "fox.cpp", "-o", exe]
        )
        times["build"] = perf_counter() - started
        started = perf_counter()
        out = check_output([exe], input=payload(data), text=True)
    records = [list(map(int, r.split())) for r in out.splitlines()]
    assert len(records) == len(same) == 459
    assert len({tuple(r[:4]) for r in records}) == 459
    times["grid"] = perf_counter() - started
    started = perf_counter()
    special = []
    failures = []
    for a, b, i, j, rank, trials in records:
        if (i, j) not in DIAGONALS:
            assert rank == 441
            continue
        assert rank == 439 and trials == 4368
        data = projections(planes[a], planes[b], (i, j), measures)
        if any("positive" in t for t in data["real"]):
            failures.append([a, b, i, j])
        special.append(dict(planes=[a, b], **data))
    assert failures == [[0, 1, 0, 1], [0, 1, 8, 9]]
    leaks = [form(*DIAGONALS[i, j]) for a, b, i, j in failures]
    repairs = []
    for q in [[int(a == i) for a in range(21)] for i in range(21)] + [
        x.row(a, b, s) for a, b in combinations(range(21), 2) for s in (1, -1)
    ]:
        if all(x.x.dot(q, r) for r in leaks):
            repairs.append([[i, v] for i, v in enumerate(q) if v])
    # Each newly exposed single deletion is contained in a successful
    # pair of deletions from the old eighteen.
    assert all(
        any(j != i and tuple(sorted((i, j))) not in DIAGONALS for j in range(18))
        for i in range(18)
    )
    assert [r for r in repairs if len(r) == 1] == [[[0, 1]], [[15, 1]]]
    times["conjugates"] = perf_counter() - started
    return dict(
        prime=P,
        rows=measures,
        prior=[2 * r - 1 for r in range(1, 6)],
        disjoint=prev["disjoint"],
        same=same,
        cross=records,
        special=special,
        failures=failures,
        repairs=repairs,
    )

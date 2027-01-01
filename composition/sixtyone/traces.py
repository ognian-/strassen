"""A joint restriction certificate for twenty marked scroll lifts on X_33."""

import json
from functools import lru_cache
from itertools import combinations_with_replacement
from math import comb
from pathlib import Path

from ._write import emit

HERE = Path(__file__).parents[2] / "artifacts/campaign61"
PRIME, ROOT, C = 331, 79, 80
SHIFT = (32, 32, 32, 32, 35)


def specialize(entry):
    num, den = entry
    return (
        sum(a * pow(ROOT, i, PRIME) for i, a in enumerate(num))
        * pow(den, -1, PRIME)
        % PRIME
    )


def inverse(matrix):
    n = len(matrix)
    a = [r + [int(i == j) for j in range(n)] for i, r in enumerate(matrix)]
    for i in range(n):
        j = next(j for j in range(i, n) if a[j][i] % PRIME)
        a[i], a[j] = a[j], a[i]
        a[i] = [(x * pow(a[i][i], -1, PRIME)) % PRIME for x in a[i]]
        for j in range(n):
            if j != i:
                a[j] = [
                    (x - a[j][i] * y) % PRIME for x, y in zip(a[j], a[i], strict=True)
                ]
    return [r[n:] for r in a]


def scrolls(family=0, root_sign=1):
    """The minors in the original five coordinates and their eleven translates."""
    setup = json.loads((HERE / "scroll_surface.json").read_text())
    change = json.loads((HERE / "scroll_basis.json").read_text())["M"]
    data = setup["sections"][family]["coefficients"]
    assert pow(ROOT, 33, PRIME) == 1 and 1 not in (
        pow(ROOT, 3, PRIME),
        pow(ROOT, 11, PRIME),
    )
    assert C * C % PRIME == specialize(data["C2"])
    matrix = inverse([[specialize(x) for x in r] for r in change])
    c, r, s, h, d = [specialize(data[k]) for k in ("c", "r", "s", "h", "d")]
    assert root_sign in [-1, 1]
    inv_c = pow(root_sign * C, -1, PRIME)
    x, a, other_a, b, other_b = [
        [m * z % PRIME for z in col]
        for m, col in zip([c, inv_c, inv_c, r, s], matrix, strict=True)
    ]
    first = [(m + h * n) % PRIME for m, n in zip(a, other_b, strict=True)]
    second = [(m + d * n) % PRIME for m, n in zip(other_a, b, strict=True)]
    minors = []
    for t1, t2, t3, t4 in [
        (b, other_b, x, x),
        (b, second, x, first),
        (x, second, other_b, first),
    ]:
        q = {}
        for i in range(5):
            for j in range(5):
                m = tuple(sorted((i, j)))
                q[m] = (q.get(m, 0) + t1[i] * t2[j] - t3[i] * t4[j]) % PRIME
        minors.append(q)
    result = []
    for k in range(11):
        phase = [pow(ROOT, 3 * (9**i) * k, PRIME) for i in range(5)]
        assert all(phase[i] ** 2 * phase[(i + 1) % 5] % PRIME == 1 for i in range(5))
        result.append(
            [
                {(i, j): v * phase[i] * phase[j] % PRIME for (i, j), v in q.items()}
                for q in minors
            ]
        )
    return result


def echelon(rows):
    pivots = {}
    for a in rows:
        row = {x: y % PRIME for x, y in a.items() if y % PRIME}
        while row:
            k = min(row)
            if k not in pivots:
                inv = pow(row[k], -1, PRIME)
                pivots[k] = {i: inv * x % PRIME for i, x in row.items()}
                break
            coeff = row[k]
            for i, x in pivots[k].items():
                y = (row.get(i, 0) - coeff * x) % PRIME
                if y:
                    row[i] = y
                else:
                    row.pop(i, None)
    return pivots


def finite_block(quad, length):
    """Use sum of coordinates as a projective chart. Return all five multiplications."""
    pivots = echelon(quad)
    basis = [m for m in combinations_with_replacement(range(5), 2) if m not in pivots]
    assert len(basis) == length
    rows = [
        {tuple(sorted((*x, j))): v for x, v in q.items()}
        for j in range(5)
        for q in quad
    ]
    assert len(echelon(rows)) == 35 - length
    # Extra slots stand for the quadratics in the basis multiplied by the chart.
    for i, m in enumerate(basis):
        row = {tuple(sorted((*m, j))): 1 for j in range(5)}
        row[(6, 6, i)] = -1
        rows.append(row)
    pivots = echelon(rows)
    assert len(pivots) == 35 and all(k[0] < 5 for k in pivots)

    @lru_cache(None)
    def project(v):
        if v[0] == 6:
            return tuple(int(i == v[2]) for i in range(length))
        values = [0] * length
        for i, t in pivots[v].items():
            if i != v:
                for j, u in enumerate(project(i)):
                    values[j] -= u * t
        return tuple(x % PRIME for x in values)

    matrices = [[project(tuple(sorted((*m, j)))) for m in basis] for j in range(5)]
    # The unit of the dehomogenized coordinate algebra is represented by ell^3.
    unit = [0] * length
    for v in combinations_with_replacement(range(5), 3):
        coeff = (1, 3, 6)[len(set(v)) - 1]
        for i, a in enumerate(project(v)):
            unit[i] = (unit[i] + a * coeff) % PRIME
    return unit, matrices


def restrictions(blocks):
    """Span degree-d evaluations by multiplying the previous independent rows."""
    unit = [x for v, _ in blocks for x in v]
    n = len(unit)
    basis = {}

    def times(vec, j):
        result = []
        off = 0
        for _, ms in blocks:
            a = [0] * len(ms[j])
            for i, col in enumerate(ms[j]):
                h = vec[off + i]
                if h:
                    for k, c in enumerate(col):
                        a[k] += h * c
            result.extend(t % PRIME for t in a)
            off += len(a)
        return result

    def append(row):
        for i in range(n):
            if row[i] % PRIME:
                if i not in basis:
                    m = pow(row[i], -1, PRIME)
                    basis[i] = [x * m % PRIME for x in row]
                    return True
                c = row[i]
                row = [(x - c * y) % PRIME for x, y in zip(row, basis[i], strict=True)]
        return False

    assert append(unit)
    todo, ranks = [unit], [1]
    for _ in range(10):
        new = []
        for row in todo:
            for j in range(5):
                candidate = times(row, j)
                if append(candidate):
                    new.append(candidate)
            if len(basis) == n:
                break
        ranks.append(len(basis))
        if not new or len(basis) == n:
            break
        todo = new
    return ranks


def certificate():
    q = scrolls()
    blocks = [finite_block(q[0] + q[j], 9) for j in range(1, 11)]
    for j in range(5):
        cut = [{tuple(sorted((v, k))): 1} for v in [j, (j + 2) % 5] for k in range(5)]
        blocks.append(finite_block(q[0] + cut, 3))
    ranks = restrictions(blocks)
    repeated = restrictions([blocks[0]] * 2)
    assert ranks[-1] == 105 and repeated[-1] == 9
    return {
        "field": [PRIME, ROOT, C],
        "lengths": [len(v) for v, _ in blocks],
        "joint_ranks": ranks,
        "duplicated_pair": repeated,
    }


def terms(degree):
    for a in range(degree + 1):
        for b in range(degree + 1 - a):
            for c in range(degree + 1 - a - b):
                for e in range(degree + 1 - a - b - c):
                    yield a, b, c, e, degree - a - b - c - e


def counts(degree, shift):
    length = 11 * degree + sum(shift)
    keep = [0] * 3
    deleted = [0] * 5
    base = 0
    for h in range(3):
        for a, b, c, e, f in terms(degree - h):
            powers = (
                16 * a + b - 2 * c + 4 * e - 8 * f,
                -8 * a + 16 * b + c - 2 * e + 4 * f,
                4 * a - 8 * b + 16 * c + e - 2 * f,
                -2 * a + 4 * b - 8 * c + 16 * e + f,
                a - 2 * b + 4 * c - 8 * e + 16 * f,
            )
            if any(x < -y for x, y in zip(powers, shift, strict=True)):
                continue
            assert sum(powers) + 11 * h + sum(shift) == length
            exponents = (a, b, c, e, f)
            missing = False
            for i in range(5):
                if not (exponents[i] or exponents[i - 2]):
                    deleted[i] += 1
                    missing = True
            if not missing:
                base += 1
            keep[h] += 1
    assert sum(keep) - sum(deleted) <= base
    return {
        "degree": degree,
        "shift": shift,
        "cost": length,
        "full_by_w": keep,
        "full": sum(keep),
        "forbidden": deleted,
        "kept": base,
    }


def dim(d):
    return (3 * d + 2) * (d + 1) // 2


def run():
    data = certificate()
    results = [counts(19, (*SHIFT[:4], t)) for t in (34, 35, 36)]
    fixed_rows = 10 * (dim(19) + dim(18))
    overlap = comb(10, 2) * 12
    bound = fixed_rows - 300 - overlap
    assert results[1]["kept"] > bound >= results[0]["kept"]
    controls = [counts(d, (v,) * 5) for d, v in [(20, 35), (19, 35)]]
    assert controls[0]["full"] > 20 * dim(20)
    assert controls[1]["full"] > fixed_rows
    return {
        "certificate": data,
        "screen": results,
        "doubled_branch_rank_bound": fixed_rows,
        "mean_overlap": overlap,
        "with_coordinate_bases": bound,
        "slack": results[1]["kept"] - bound,
        "preliminary": controls,
    }


if __name__ == "__main__":
    emit(run)

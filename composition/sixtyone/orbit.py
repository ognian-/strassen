"""One rational vector on the Fermat fourfold, in raw residue coordinates."""

from collections import Counter
from itertools import combinations, permutations
from math import comb, gcd

import numpy as np

from .horizons import emit

A = (19, 7, 13, 10, 28, 22)
V = {t: tuple(t * i % 33 for i in A) for t in range(1, 33) if gcd(33, t) == 1}
S = {t * t % 11 for t in range(1, 11)}
P = {t: int(t % 11 in S) for t in V}
TRIPLE = ((0, 2, 8, 0, 8, 11), (1, 18, 0, 4, 6, 0), (4, 0, 9, 16, 0, 0))
SEEDS = ((32, 0, 0, 0, 0, 0), (29, 1, 0, 0, 2, 0), (28, 2, 0, 0, 2, 0))
HARD = (
    ((0, 0, 3, 21, 9, 0), (3, 15, 12, 0, 3, 0), (21, 6, 0, 6, 0, 0)),
    ((0, 0, 7, 15, 11, 0), (5, 14, 0, 2, 1, 11), (21, 6, 4, 0, 2, 0)),
    ((0, 2, 9, 3, 8, 11), (1, 18, 1, 7, 6, 0), (4, 0, 10, 19, 0, 0)),
)


def turn(b, r=1):
    return b[r:5] + b[:r] + b[5:]


def quadratic(B):
    """Reduce R and its quadratic relation by Phi_33 over the integers."""
    f = [1] + [0] * 20
    for i in range(1, 21):
        f[i] = (f[i - 3] if i >= 3 else 0) + int(i == 11) - int(i in (1, 12))
    # Check Phi_33 times (x^3-1)(x^11-1) against (x^33-1)(x-1).
    assert sum(f) == 1
    product = [0] * 35
    for i, a in enumerate(f):
        for j, s in ((0, 1), (3, -1), (11, -1), (14, 1)):
            product[i + j] += s * a
    assert product == [1, -1] + [0] * 31 + [-1, 1]

    def reduce(poly):
        q = poly.copy()
        for i in range(32, 19, -1):
            c = q[i]
            for j, a in enumerate(f):
                q[i - 20 + j] -= c * a
        assert not any(q[20:])
        return q[:20]

    z = [1] + [0] * 32
    for b in B:
        k = 17 * b % 33
        z = [(-1) ** b * (z[(i - k) % 33] - z[(i + k) % 33]) for i in range(33)]
    z = [-z[i] - 2 * z[(i - 11) % 33] for i in range(33)]
    q = reduce(
        [
            sum(z[j] * z[(i - j) % 33] for j in range(33)) - 12 * z[i] + 3 * (i == 0)
            for i in range(33)
        ]
    )
    assert not any(q)
    return {"Phi33": f, "R": reduce(z), "R_squared_minus_12R_plus_3": q}


def cyclotomic():
    assert len(V) == 20 and all(sum(v) == 99 for v in V.values())
    assert all(turn(v) == V[16 * t % 33] for t, v in V.items())
    gamma = {}
    for t, v in V.items():
        key = (t % 3, P[t])
        g, labels = gamma.setdefault(key, (sorted(v[:5]), []))
        assert g == sorted(v[:5])
        labels.append(t)
    B = gamma[2, 1][0]
    assert sum(S) == 22
    lifting = []
    for residues in (S, set(range(1, 11)) - S):
        lifts = sorted(t for t in V if t % 11 in residues)
        assert sorted(3 * (x * 4 % 11) for x in residues) == sorted(
            t for t in range(1, 33) if t % 11 in residues and t % 3 == 0
        )
        assert {4 * x % 11 for x in residues} == residues
        lifting.append([sum(residues), lifts])
    assert sorted(gamma[2, 0][0] + [33 - b for b in B]) == lifting[0][1]
    assert sorted(gamma[1, 1][0] + B) == lifting[1][1]
    assert all({t * b % 33 for t in V} == set(V) for b in B)
    assert sorted(gamma[2, 0][0] + B + [11]) == list(range(2, 33, 3))
    assert {pow(3, i, 11) for i in range(5)} == S and pow(3, 5, 11) == 1
    assert pow(16, 5, 33) == 1 and 16 % 3 == 1
    assert len({(19 * t) % 33 for t in V}) == 20
    w = [[2 * (j == i) + (j == (i + 1) % 5) for j in range(6)] for i in range(5)]
    w.append([0] * 5 + [3])
    cols = list(zip(*w))
    assert turn(cols[0]) == cols[4] and turn(cols[5]) == cols[5]
    walks = []
    for r in range(5):
        t = pow(16, r, 33)
        y = tuple(sum(a * b for a, b in zip(V[t], col)) for col in cols)
        assert y == turn((66, 33, 33, 33, 66, 66), r)
        assert all(turn(col, r) == cols[(j - r) % 5] for j, col in enumerate(cols[:5]))
        walks.append([t, [i for i, b in enumerate(y) if b == 66]])
    return {
        "gamma_by_mod3_and_square": [[*q, g, l] for q, (g, l) in sorted(gamma.items())],
        "sum_and_lifts": lifting,
        "relative_factor": quadratic(B),
        "orbit_labels": [
            [pow(16, i, 33) * t % 33 for t in (1, -1, 7, -7)] for i in range(5)
        ],
        "norm_R_squared": 3 ** len(V),
        "rotations_and_cubic": walks,
        "one_summand_thresholds": sorted({min(33 - x for x in v) for v in V.values()}),
    }


def rows_for(words):
    """Independent direct recomputation on a small ordered list of columns."""
    rows = {}
    for i, b in enumerate(words):
        for t, v in V.items():
            z = tuple(x + y for x, y in zip(v, b))
            if max(z) <= 32:
                rows.setdefault(z, []).append((i, t))
    return tuple(sorted(tuple(r) for r in rows.values()))


def baseline():
    c = {t: 1 for t in V}
    c.update({1: -1, 16: 2, 19: 2, 25: 2})
    u = (1, -1, 1)
    original = rows_for(TRIPLE)
    assert len(original) == 8
    for r in range(5):
        m = pow(16, r, 33)
        rotated = rows_for(tuple(turn(b, r) for b in TRIPLE))
        assert rotated == tuple(
            sorted(tuple((i, m * t % 33) for i, t in row) for row in original)
        )
        d = {m * t % 33: z for t, z in c.items()}
        assert all(sum(d[t] * u[i] for i, t in row) == 0 for row in rotated)
        if r:
            assert any(sum(c[t] * u[i] for i, t in row) for row in rotated)
    return {
        "exponents": TRIPLE,
        "rows": original,
        "free_c_otherwise_one": [[t, h] for t, h in c.items() if h != 1],
        "free_u": u,
        "norm_two_against_two": [1, 3**20],
    }


def compositions(k):
    """All exponents via five distinct cuts. Remove only x_5^22 S_(k-22)."""
    m = np.array(list(combinations(range(k + 5), 5)), dtype=np.int16)
    u = np.empty((len(m), 6), np.int16)
    u[:, 0] = m[:, 0]
    u[:, 1:5] = np.diff(m, axis=1) - 1
    u[:, 5] = k + 4 - m[:, 4]
    b = u[u[:, 5] < 22]
    assert len(b) == comb(k + 5, 5) - comb(k - 17, 5)
    return b


def incidence(k):
    b = compositions(k)
    width = 33 ** np.arange(5, -1, -1, dtype=np.int64)
    keys = []
    # Enumerate *all* live products, not just character differences.
    for t, v in V.items():
        z = b + np.asarray(v, np.int16)
        keep = np.flatnonzero((z <= 32).all(axis=1))
        keys.append((keep, np.full(len(keep), t, np.int16), z[keep] @ width))
    column, label, key = [np.concatenate(v) for v in zip(*keys)]
    del keys
    _, row, count = np.unique(key, return_inverse=True, return_counts=True)
    live = np.bincount(column, minlength=len(b)) > 0
    free = tuple(map(tuple, b[~live].tolist()))
    collected = np.unique(column[count[row] > 1]).size
    rounds = [int(collected)]
    while True:
        used = live[column]
        d = np.bincount(row[used], minlength=len(count))
        alone = (d[row] == 1) & used
        if not alone.any():
            break
        live[column[alone]] = False
        rounds.append(int(live.sum()))
    rows = {}
    for i, t, j in zip(column[used].tolist(), label[used].tolist(), row[used].tolist()):
        rows.setdefault(j, []).append((i, t))
    # A row collision forces equality modulo <a>. Split at that coarseness.
    words = {int(i): tuple(b[i].tolist()) for i in np.flatnonzero(live)}
    parts = {}
    loc = {}
    for i, w in words.items():
        h = tuple((x - 7 * w[0] * y) % 33 for x, y in zip(w, A))
        points, lines = parts.setdefault(h, ([], []))
        loc[i] = h, len(points)
        points.append(w)
    for r in rows.values():
        h = loc[r[0][0]][0]
        assert all(loc[i][0] == h for i, t in r) and len(r) > 1
        parts[h][1].append(tuple(sorted((loc[i][1], t) for i, t in r)))
    groups = []
    for points, lines in parts.values():
        block = tuple(sorted(lines))
        assert rows_for(points) == block
        groups.append((tuple(points), block))
    data = {
        "degree": k,
        "columns_after_x5": len(b),
        "repeated_part": comb(k - 17, 5),
        "other_invisible": len(free),
        "collision_rows": int((count > 1).sum()),
        "collected_and_rounds": rounds,
        "arities": sorted(Counter(map(len, rows.values())).items()),
        "block_sizes": sorted(Counter(len(w) for w, r in groups).items()),
    }
    return data, free, groups


def minors(n, rows):
    """Retain the ordered character labels of every nonzero permutation term."""
    for subset in combinations(rows, n):
        table = tuple(dict(row) for row in subset)
        terms = []
        for p in permutations(range(n)):
            labels = tuple(r.get(i) for i, r in zip(p, table))
            if None not in labels:
                terms.append(labels)
        if terms:
            costs = tuple(sum(P[t] for t in term) for term in terms)
            assert len({sum(t % 3 == 1 for t in term) for term in terms}) == 1
            yield subset, terms, costs


def classify(n, rows):
    best = None
    for subset, labels, costs in minors(n, rows):
        # A two-term determinant with unequal norms. Two rows can already suffice
        # on one pair if the remaining columns are subsequently forced.
        if len(costs) == 2 and costs[0] != costs[1]:
            kind = "parallel" if sum(x != y for x, y in zip(*labels)) == 2 else "cycle"
        elif costs.count(min(costs)) == 1:
            kind = "valuation"
        else:
            continue
        priority = ("parallel", "cycle", "valuation").index(kind)
        if best is None or priority < best[0]:
            best = (priority, kind, subset, labels, costs)
        if priority == 0:
            break
    return best[1:] if best else ("residual", rows, [], [])


def canonical(words):
    return min(tuple(sorted(turn(b, r) for b in words)) for r in range(5))


def signed(rows):
    result = []
    for p in permutations(range(len(rows))):
        term = tuple(dict(row).get(i) for row, i in zip(rows, p))
        if None not in term:
            sign = (-1) ** sum(x > y for x, y in combinations(p, 2))
            result.append((sign, term, sum(P[t] for t in term)))
    return result


def hard_minors():
    blocks = []
    for words in HARD:
        rows = rows_for(words)
        assert classify(3, rows)[0] == "residual" and canonical(words) == words
        blocks.append(
            {"words": words, "rows": rows, "first_three_terms": signed(rows[:3])}
        )
    expected = [
        [(1, (4, 29, 7), 1), (-1, (4, 2, 1), 2), (-1, (16, 17, 7), 1)],
        [(-1, (4, 2, 29), 1), (-1, (2, 17, 16), 1), (1, (2, 2, 31), 1)],
        [(1, (17, 19, 1), 1), (-1, (10, 26, 1), 2), (1, (10, 31, 29), 1)],
    ]
    assert [b["first_three_terms"] for b in blocks] == expected
    assert P[-7 % 33] and 3**5 % 4 == 3
    for u, v in ((17, 29), (19, 10), (1, 31)):
        assert u in {v * pow(16, r, 33) % 33 for r in range(5)}
    return blocks


def squares(L):
    """One vector, summing over all characters before testing each equation."""
    table = []
    for b in L:
        i = b.index(max(b))
        t = (7 if b[i] == 32 else 2) * pow(16, -i, 33) % 33
        h = tuple(
            32 - x + 33 * (j == i) - 2 * y for j, (x, y) in enumerate(zip(V[t], b))
        )
        assert min(h) >= 0 and sum(h) == 62
        candidates = []
        for u, w in V.items():
            for j in range(6):
                e = tuple(
                    32 - x + 33 * (r == j) - y for r, (x, y) in enumerate(zip(w, h))
                )
                if min(e) < 0:
                    continue
                assert sum(e) == 64
                assert e[5] < 44  # q*q
                for a in L:
                    other = tuple(x - y for x, y in zip(e, a))
                    if min(other) >= 0:
                        assert other[5] < 22  # a*q
                        if other in L:
                            candidates.append((a, other, u, j))
        assert candidates == [(b, b, t, i)]
        table.append([b, t, i, h, 33 - V[t][i]])
    return table


def run():
    data = {
        "character": A,
        "arithmetic": cyclotomic(),
        "triple": baseline(),
        "degrees": [],
        "last_orbits": hard_minors(),
    }
    for k in range(28, 34):
        info, free, groups = incidence(k)
        stats = Counter()
        residual = Counter()
        examples = {}
        inherited = 0
        for words, rows in groups:
            assert len(words) in (2, 3)
            if len(words) == 3:
                # Count actual translations of the five degree-29 blocks.
                base = tuple(map(min, zip(*words)))
                normal = tuple(tuple(a - b for a, b in zip(w, base)) for w in words)
                inherited += canonical(normal) == canonical(TRIPLE)
            key, *witness = classify(len(words), rows)
            stats[key] += 1
            if key == "residual":
                residual[canonical(words)] += 1
            examples.setdefault(key, [words, *witness])
        assert residual == ({h: 5 for h in HARD} if k == 33 else {})
        if k == 29:
            assert inherited == len(groups) == 5
        info["classes"] = stats
        info["translated_triples"] = inherited
        info["examples"] = examples
        if k < 32:
            assert not free
        if k == 32:
            assert sorted(free) == sorted(turn(b, r) for b in SEEDS for r in range(5))
            data["second_derivative"] = squares(free)
        if k == 33:
            assert len(free) == 95
            info["free_rotation_representatives"] = sorted(
                {min(turn(b, r) for r in range(5)) for b in free}
            )
        data["degrees"].append(info)
    return data


if __name__ == "__main__":
    emit(run)

"""One extra representative at a prime index, or the other cubic family at three."""

from collections import Counter
from itertools import combinations, product

import numpy as np
from sympy import Matrix

from ..fiftynine.addressjets import old
from .horizons import emit
from .orbit_lattice import CORNERS, cyclic, forms


def inverse(word, p):
    A = cyclic(word)
    B = p * Matrix(A.tolist()).inv()
    assert all(x.is_Integer for x in B)
    return np.array(B.tolist(), np.int64)


def shifts(word):
    return np.array(
        [[word[(i - j) % 33] for j in range(33)] for i in CORNERS], np.int64
    )


def phase():
    E, _, _ = forms()
    data = old(61, "orbit_symmetry")
    J = np.array(data["matrix"])
    R = E[[16 * i % 33 for i in CORNERS], :]
    Ri = E[[31 * i % 33 for i in CORNERS], :]
    T = np.roll(E, 1, axis=0)[list(CORNERS)]
    assert np.array_equal(J @ R, Ri @ J)
    assert np.array_equal(
        J @ np.linalg.matrix_power(T, 11), np.linalg.matrix_power(T, 11) @ J
    )
    assert np.array_equal(R @ T, np.linalg.matrix_power(T, 31) @ R)
    tried = 0
    for (defect, _, purchases), n in data["price"]["nonunits_replacement_purchases"]:
        if len(defect) == 1:
            assert purchases >= 27
            tried += n
    assert tried == 240
    pairs = set()
    witnesses = {}
    total = 0
    counts = Counter()
    for w, n, s in old(61, "orbit_lattice")["census"]["orbit_representatives"]:
        if len(s) != 1:
            continue
        assert n == 330
        p = s[0]
        for j in range(5):
            step = pow(16, j, 33)
            x = tuple(w[i * step % 33] for i in range(33))
            M = inverse(x, p)
            bad = np.flatnonzero(~((M @ J @ shifts(x) % p).any(axis=0))).tolist()
            counts[p, len(bad)] += 2
            total += 2  # negative gives the same schedule
            assert len(bad) <= 6
            base = sorted({i % 11 for i in bad})
            assert len(base) * 3 == len(bad)
            if len(base) == 2:
                # The cyclic stock itself moves under a change of frame.
                moved = bool((M @ R @ R @ cyclic(x) % p).any())
                gap = min(base[1] - base[0], 11 - base[1] + base[0])
                witnesses.setdefault(gap, [x, p, bad, moved])
                pairs.update(
                    tuple(sorted((a + h) % 11 for h in base)) for a in range(11)
                )
    assert total == tried
    assert pairs == {
        tuple(sorted([a, (a + h) % 11])) for a in range(11) for h in (2, 3)
    }
    return {
        "representatives": sorted(witnesses.items()),
        "bad_pairs": sorted(pairs),
        "counts": sorted(counts.items()),
    }


def reduce(C):
    H = {}
    for row in C.tolist():
        q = np.array(row)
        for i, v in sorted(H.items()):
            q = (q - q[i] * v) % 3
        if q.any():
            i = np.flatnonzero(q)[0]
            H[i] = q * q[i] % 3
    return np.stack(list(H.values()))


def quotient(a, b):
    C = inverse(a, 3) @ shifts(b) % 3
    assert np.array_equal(C, np.tile(C[:, :11], 3))
    D = reduce(C[:, :11])
    assert len(D) == 5
    words = np.array(list(product(range(3), repeat=5))[1:]) @ D % 3
    weights = Counter(np.count_nonzero(words, axis=1).tolist())
    assert weights == {6: 132, 9: 110}
    blocks = {
        tuple(np.flatnonzero(w == 0).tolist())
        for w in words
        if np.count_nonzero(w) == 6
    }
    assert len(blocks) == 66
    assert Counter(t for w in blocks for t in combinations(w, 4)) == Counter(
        combinations(range(11), 4)
    )
    return blocks, {
        "weights": sorted(weights.items()),
        "rows": D.tolist(),
        "through_zero": sorted(w for w in blocks if 0 in w),
    }


def calendar(A):
    p = tuple(range(11))
    front = next(
        (
            x
            for x in combinations(p, 6)
            if all(len(set(x).intersection(b)) < 5 for b in A)
        ),
        None,
    )
    if front is None:
        front = next(x for x in combinations(p, 5) if x not in A)
    order = front + tuple(x for x in p if x not in front)
    values = []
    for m in range(34):
        hits = Counter((order * 3)[:m])
        values.append(m - max(sum(hits[i] for i in w) for w in A))
    tariffs = [next(i for i, v in enumerate(values) if v > d) for d in range(18)]
    return {"order": order, "distance": values, "tariffs": tariffs}


def run():
    data = old(61, "orbit_lattice")["two_families"]
    a, b = data["readings"]
    A, left = quotient(a, b)
    B, right = quotient(b, a)
    assert {tuple(sorted(-t % 11 for t in z)) for z in A} == B
    assert not A & B
    schedules = [calendar(BB) for BB in (A, B, A | B)]
    for i, c in enumerate(schedules):
        tier = (5, 6 if i < 2 else 7, 8, 9, 10, 11)
        assert c["tariffs"] == [11 * q + r for q in range(3) for r in tier]
    return {
        "phase": phase(),
        "left": left,
        "right": right,
        "common": sorted(A & B),
        "schedules": schedules,
    }


if __name__ == "__main__":
    emit(run)

"""Third-dimension shortening and exact fourth-dimension lifts on labelled cubic blocks."""

from collections import Counter
from itertools import product

import numpy as np

from .horizons import emit
from .meridian_tariff import BASIS

ALL = np.array(list(product([0, 1, -1], repeat=3)), dtype=np.int16)
# Projective directions. Two further positions are on the first coordinate plane.
D = np.array(
    [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [1, -1, 0]]
    + [[x, y, 1] for x in [0, 1, -1] for y in [0, 1, -1] if x or y],
    dtype=np.int16,
)
S = (D @ D.T + 1) % 3 - 1


def signed_candidates(n):
    """Basis chosen by successive maximal multiplicities outside the span so far."""
    m = [0] * 13

    def fill(j, remaining):
        if not remaining:
            yield tuple(m)
        elif j < 13:
            cap = m[1] if j < 5 else m[2]
            if remaining <= (13 - j) * cap:
                yield from fill(j + 1, remaining)
                for k in range(1, min(remaining, cap) + 1):
                    for t in (k, -k):
                        m[j] = t
                        yield from fill(j + 1, remaining - k)
                m[j] = 0

    for a in range(1, n - 5):
        for b in range(1, a + 1):
            for c in range(1, min(b, n - a - b) + 1):
                m[:3] = [a, b, c]
                yield from fill(3, n - a - b - c)


def shortened(n):
    """Check all thirteen projective readings, then keep the viable short matrices."""
    T = np.array(list(signed_candidates(n)), dtype=np.int16)
    assert (np.abs(T).sum(axis=1) == n).all()
    signs = T @ S
    return len(T), T[((signs != 0) & (signs % 3 == 0)).all(axis=1)]


def columns(m, extra=None):
    """Choose one copy of each basis column as the first three."""
    T = list(np.repeat(np.sign(m)[:, None] * D, abs(m), axis=0))
    for j in range(3):
        i = next(i for i, v in enumerate(T) if np.array_equal(v, D[j]))
        T[j], T[i] = T[i], T[j]
    if extra is not None:
        T += [extra, -extra]
    return np.asarray(T)


def heights(n, repeat):
    """After three normalizations, determine the last label by the total row sum."""
    a = np.array(list(product([0, 1, -1], repeat=n - 4)), dtype=np.int16)
    return np.column_stack((a, (-repeat - a.sum(axis=1)) % 3)).astype(np.int16)


def eliminate(T, Y, repeat):
    """All shortened rows pass. Remaining projective vectors have last coordinate one."""
    assert np.array_equal(D[:3], T[:3])
    readings = (ALL @ T.T + 1) % 3 - 1
    assert (readings.sum(axis=1)[1:] != 0).all() and (
        readings.sum(axis=1) % 3 == 0
    ).all()
    last = 0
    for row in readings:
        value = ((Y + row[3:] + 1) % 3 - 1).sum(axis=1) + row[:3].sum() + repeat
        Y = Y[value != 0]
        last += 1
        if not len(Y):
            break
    return last, Y


def audit(n, matrices, repeat, opposite):
    history = Counter()
    Y = heights(n, repeat)
    for m in matrices:
        for extra in D if opposite else (None,):
            T = columns(m, extra)
            assert len(T) == n
            last, survive = eliminate(T, Y, repeat)
            history[last] += 1
            assert not len(survive)
    return {
        "length": n + repeat,
        "repeat": repeat,
        "short": n,
        "opposite_pair": opposite,
        "height_vectors_per_case": len(Y),
        "trials": sum(history.values()) * len(Y),
        "last_dead_row_counts": sorted(history.items()),
    }


def fifth():
    """Local lift test only, fixing the fifteen-column matrix and appended direction."""
    pivots = [0, 2, 5, 10]
    order = pivots + [i for i in range(15) if i not in pivots]
    T = np.array(BASIS[4], dtype=np.int16)[:, order]
    A = np.array(list(product(range(3), repeat=4)), dtype=np.int16) @ T
    assert len({tuple(row[:4] % 3) for row in A}) == 81
    Z = np.array(list(product(range(3), repeat=10)), dtype=np.int16)
    stats = []
    for r in range(1, 9):
        H = np.column_stack((Z, (-Z.sum(axis=1) - r) % 3)).astype(np.int16)
        for i, row in enumerate(A):
            H = H[
                ((H + row[4:] + 1) % 3 - 1).sum(axis=1)
                + ((row[:4] + 1) % 3 - 1).sum()
                + r
                != 0
            ]
            if not len(H):
                break
        stats.append([r, i + 1, len(H)])
        if r == 6:
            G = [v + [0] * r for v in T.tolist()] + [[0] * 4 + H[0].tolist() + [1] * r]
    assert [c for _, _, c in stats] == [0, 0, 0, 0, 0, 360, 6300, 22030]
    return {"column_order": order, "repeat_probes_survivors": stats, "matrix_21": G}


def run():
    """Lower certificate for a four-dimensional blind subspace, and a length-15 control."""
    assert np.array_equal(S @ S, 9 * np.eye(13, dtype=int))
    report = []
    cases = []
    for n in (10, 11, 12):
        count, M = shortened(n)
        report.append([n, count, len(M), M.tolist()])
        for repeat in range(2, 15 - n):
            cases.append(audit(n, M, repeat, False))
        if n == 10:
            cases.append(audit(12, M, 2, True))
    assert [r[:3] for r in report] == [
        [10, 65434, 11],
        [11, 129032, 21],
        [12, 262822, 67],
    ]
    control = Counter()
    for c in product((0, -1, 1), repeat=4):
        r = sum((sum(x * y for x, y in zip(c, t)) + 1) % 3 - 1 for t in zip(*BASIS[4]))
        assert not r % 3 and bool(r) == any(c)
        control[r] += 1
    return {
        "directions": D.tolist(),
        "shortened_n_tested_passed_m": report,
        "cases": cases,
        "trials": sum(a["trials"] for a in cases),
        "fifteen": BASIS[4],
        "imbalance": sorted(control.items()),
        "one_fifth_lift": fifth(),
    }


if __name__ == "__main__":
    emit(run)

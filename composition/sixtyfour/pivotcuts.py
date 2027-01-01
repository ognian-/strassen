"""Short integer repairs using parity obligations and all four old addresses."""

from collections import defaultdict
from itertools import combinations, product

from ._write import emit
from .pivotodd import inputs, np, past


def trial(A, y, I, avail, d, tags, want):
    # For 1 to 3 spares with coefficients of magnitude 1 it suffices to
    # enumerate the syndrome supports. Solve at the old addresses exactly.
    cls = defaultdict(list)
    for i, t in enumerate(tags):
        cls[t].append(i)
    seeds = []
    if d <= 1:
        seeds.extend((v,) for v in cls[want])
    if d <= 2:
        seeds.extend((i, j) for i, x in enumerate(tags) for j in cls[want ^ x] if i < j)
    if d == 3:
        seeds.extend(
            (i, j, k)
            for i, j in combinations(range(len(tags)), 2)
            for k in cls[want ^ tags[i] ^ tags[j]]
            if k > j
        )
    T = A[:, I]
    # Choose ±1 readings with left inverse of denominator 4, using the
    # independent subpanel of the original tests.
    for a in combinations(range(len(y)), 4):
        S = T[list(a)]
        if abs(round(np.linalg.det(S))) == 16:
            break
    else:
        raise AssertionError
    M = S.T
    assert np.array_equal(M @ S, 4 * np.eye(4, dtype=int))
    records = []
    for size in (1, 2, 3):
        J = np.array(
            [[avail[i] for i in v] for v in seeds if len(v) == size], dtype=int
        )
        if not len(J):
            continue
        row = np.asarray(list(product((1, -1), repeat=size)))
        slots = np.repeat(J, len(row), axis=0)
        weights = np.tile(row, (len(J), 1))
        z = y - (A[:, slots].transpose((1, 0, 2)) @ weights[:, :, None])[:, :, 0]
        u = z[:, list(a)] @ M.T
        ok = np.all(u % 4 == 0, axis=1) & np.all((u @ T.T) == 4 * z, axis=1)
        for k in np.flatnonzero(ok):
            v = {int(i): int(x) for i, x in zip(I, u[k] // 4) if x}
            v.update({int(i): int(x) for i, x in zip(slots[k], weights[k])})
            records.append(v)
    for x, z in combinations(records, 2):
        if not (x.keys() & z.keys()):
            return len(seeds), len(records), [sorted(x.items()), sorted(z.items())]
    return len(seeds), len(records), None


def run():
    output = []
    P = past(64, "pivotodd")
    for n, H, rows, cols, C, I, y, avail in inputs():
        _, V, costs = P[n]
        if V[1] in (0, None):
            continue
        result = []
        for i, (J, a, b) in enumerate(rows):
            if sum(v != "0" for v in a) > 1:
                a, b = b, a
            extra = np.asarray(list(map(int, b))) @ H[J]
            goal = np.asarray(list(map(int, a))) @ H[J]
            _m, d, w, t = costs[i]
            A = np.vstack([C, extra])
            rhs = np.r_[y, goal[I] @ np.array([1, -1, 1, 1]) // 2]
            k, l, win = trial(A, rhs, I, avail, d, t, w)
            result.append([i, d, k, l, win])
            if win and d == V[1]:
                break
        print(n, [q[:4] + [bool(q[4])] for q in result], flush=True)
        output.append([n, result])
    return output


if __name__ == "__main__":
    emit(run)

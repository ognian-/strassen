"""First common stopping horizons with the three untouched fees."""

from ..fortyseven.common import past
from ._write import emit


def trial(q, F, limit):
    Q = 1009000000
    r = 3 * q - 2 * q // 3
    x = [0] * (3 * q)
    u = [[0] * r for _ in x]

    def step(v, U, f, k):
        terms = {}
        for i, z in enumerate(v):
            a = 1 + (i % 3 == 0)
            m, w = divmod(z + a * f, Q)
            if not w:
                return
            row = U[i].copy()
            if k is not None:
                row[k] += a
            terms.setdefault(m, []).append((w, row))
        y = []
        V = []
        for m, D in sorted(terms.items()):
            h, z = divmod(sum(t for t, y in D), Q)
            if not z:
                return
            b = len(D) - 1 - h
            y.extend([m * Q] * b + [m * Q + z] + [(m + 1) * Q] * h)
            V.extend(
                [[0] * r] * b
                + [[sum(g) for g in zip(*(v for t, v in D))]]
                + [[0] * r] * h
            )
        return y, V, len(terms)

    def rank(R):
        B = {}
        for a in R:
            x = a
            while any(y % 101 for y in x):
                j = next(i for i, t in enumerate(x) if t % 101)
                if j not in B:
                    B[j] = x
                    break
                T = B[j]
                x = [(T[j] * a - x[j] * b) % 101 for a, b in zip(x, T)]
        return len(B)

    accepted = []
    for j in range(limit):
        v = step(x, u, F[j % r], j % r)
        if not v:
            return [q, j + 1, accepted]
        x, u, n = v
        if q == 1 and j == 419:
            print("step420", u, n, flush=True)
            assert n < r
        if n >= r and rank(u) == r:
            w = step(x, u, 1, None)
            if w and rank(w[1]) == r:
                accepted.append(j + 1)
    return [q, 0, accepted]


def run():
    F = past(65, "choiceschain")[1][1][4][6]
    assert F[:3] == [3000000, 96000000, 121000000]
    rows = [trial(1, F, 3500)]
    rows.extend(trial(q, F, rows[0][1] or 1500) for q in range(2, 7))
    ok = set(rows[0][2])
    joint = []
    for q, t, A in rows:
        ok &= set(A)
        joint.append(sorted(ok))
        print(q, t, len(A), A[:3], len(ok), sorted(ok)[:3], flush=True)
    return {"control": F, "steps": rows, "joint": joint}


if __name__ == "__main__":
    emit(run)

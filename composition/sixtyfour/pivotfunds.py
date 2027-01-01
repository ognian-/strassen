"""Integral diagonal cuts on the actual 28 crossed Walsh boards."""

from itertools import combinations

from ._write import emit
from .pivotodd import inputs, np


def first(A, y, items):
    """Solve over the integers by elementary column operations."""
    M = np.column_stack([A[:, items], y]).astype(object)
    n = len(items)
    Q = np.column_stack([np.eye(n, dtype=int), np.zeros(n, dtype=int)]).astype(object)
    k = 0
    for i in range(len(y)):
        while True:
            z = M[i, k:n]
            if not np.any(z):
                if M[i, n]:
                    return None
                break
            p = min((abs(x), j) for j, x in enumerate(z, k) if x)[1]
            for B in (M, Q):
                B[:, [k, p]] = B[:, [p, k]]
            quot = M[i, k + 1 :] // M[i, k]
            for B in (M, Q):
                B[:, k + 1 :] -= B[:, k, None] * quot
            if np.any(M[i, k + 1 : n]):
                continue
            if M[i, n]:
                return None
            k += 1
            break
    return {i: -int(v) for i, v in zip(items, Q[:, n]) if v}


def signed(A, y, items):
    def tag(v):
        return sum(int(a) << (6 * j) for j, a in enumerate(v))

    goal = tag(y)
    lookup = {}
    for i in items:
        t = tag(A[:, i])
        lookup.setdefault(t, (i, 1))
        lookup.setdefault(-t, (i, -1))
    if goal in lookup:
        return dict([lookup[goal]])
    for a, b in combinations(lookup, 2):
        c = goal - a - b
        if c in lookup:
            d = {}
            for t in (a, b, c):
                k, w = lookup[t]
                d[k] = d.get(k, 0) + w
            return {k: z for k, z in d.items() if z}
    return None


def columns(A, y, items, three=True):
    remaining = list(items)
    out = []
    while len(out) < (3 if three else 2):
        r = signed(A, y, remaining)
        if r is None:
            r = first(A, y, remaining)
        if not r:
            break
        assert np.array_equal(A[:, list(r)].astype(object) @ list(r.values()), y)
        remaining = [v for v in remaining if v not in r]
        out.append(sorted(r.items()))
    return out


def run():
    report = []
    for n, H, rows, cols, C, I, y, avail in inputs():
        s = 2 if n in [19, 23] else 1
        alternatives = []
        for J, a, b in rows:
            if sum(v != "0" for v in a) > 1:
                a, b = b, a
            firstrow = {x: int(v) for x, v in zip(J, a) if int(v)}
            assert len(firstrow) == 1
            alternatives.append({x: int(v) for x, v in zip(J, b) if int(v)})
        assert all(not firstrow.keys() & a.keys() for a in alternatives)

        def select(parts, firstrow=firstrow, C=C, y=y, s=s, H=H, avail=avail, I=I):
            multi = [firstrow, *parts]
            extra = [np.asarray(list(f.values())) @ H[list(f)] for f in multi]
            need = int(extra[0][I] @ np.array([1, -1, 1, 1]))
            assert abs(need) == 2
            assert np.array_equal(
                y[np.where((C == extra[0]).all(axis=1))],
                np.full(np.count_nonzero((C == extra[0]).all(axis=1)), need // 2),
            )
            A = np.vstack([C, *extra])
            rhs = s * np.r_[y, [need // 2] * len(multi)]
            col = columns(A, rhs, avail + I)
            return [s, [sorted(r.items()) for r in multi], col]

        candidates = []
        for f, g in combinations(alternatives, 2):
            if f.keys() & g.keys():
                continue
            selected = select([f, g])
            candidates.append(selected)
            if len(selected[2]) == 3:
                break
        if max((len(t[2]) for t in candidates), default=0) < 2:
            for a in alternatives:
                selected = select([a])
                candidates.append(selected)
                if len(selected[2]) >= 2:
                    break
        best = max(
            candidates,
            key=lambda t: (min(len(t[1]), len(t[2])), len(t[2]), -sum(map(len, t[2]))),
        )
        report.append([n, best])
        print(n, s, len(best[1]), list(map(len, best[2])), flush=True)
    return report


if __name__ == "__main__":
    emit(run)

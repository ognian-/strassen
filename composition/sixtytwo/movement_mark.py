"""One marked contraction for two-weighted-line ambiguity and a last supplier."""

from collections import Counter
from math import comb

import numpy as np

from ..sixty import movement_lines as m
from ..sixtyone import movement_backwards as r
from ._write import emit


def side(a, x, h):
    return (
        [1] * (a - x) + ([x] if x else [])
        if 0 <= x <= a and x != 1 and a - x + int(bool(x)) + bool(h) >= 3
        else []
    )


def board(h, a, b, t, z, x, y):
    # z is a heavy outsider and t counts singleton outsiders.
    n = a + b + t + h + z
    cost = sum(comb(j, 2) for j in (h, x, y, z))
    c = Counter()
    for A, B, X, Y in ((a, b, x, y), (b, a, y, x)):
        l = comb(n - 1, 2) - cost - comb(A + h - 1, 2) + comb(X, 2) + comb(h, 2)
        c[l] += A - X
        c[l - (X - 1) * (n - A - h)] += X
    c[comb(n - h, 2) - sum(comb(j, 2) for j in (a, b, z))] += h
    c[comb(n - 1, 2) - cost] += t
    c[comb(n - z, 2) - comb(h, 2) - comb(x, 2) - comb(y, 2)] += z
    assert sum(c.values()) == n
    return tuple(sorted(c.elements()))


def recover(degrees, h, groups):
    t = groups.count(1)
    masses = [x for x in groups if x > 1]

    if len(masses) == 3:
        n = len(degrees)
        needed = comb(n, 3) - sum(comb(x, 3) for x in masses) - sum(degrees) // 3
        (z,) = {z for z in masses if comb(z, 2) * (n - z) == needed}
        masses.remove(z)
    else:
        z = 0
    a, b = masses

    def allowed(u):
        return [x for x in range(u) if side(u, x, h) and (not z or not x)]

    hits = set()
    for x in allowed(a):
        for y in allowed(b):
            if board(h, a, b, t, z, x, y) == degrees:
                hits.add((z, tuple(sorted(((a, x), (b, y))))))
    assert len(hits) == 1
    return hits.pop()


def survey(maximum):
    rows = Counter()
    for n in range(5, maximum + 1):
        for q, p, u, h in m.models(n):
            if not u or not m.contracts(q, p, u, h):
                continue
            a, b = sum(p), sum(u)
            x, y, z = [max((i for i in v if i > 1), default=0) for v in (p, u, q)]
            t = q.count(1)
            degrees = m.profile(q, p, u, h)
            assert board(h, a, b, t, z, x, y) == degrees
            ans = recover(degrees, h, sorted([a, b, *q]))
            assert ans == (z, tuple(sorted(((a, x), (b, y)))))
            rows[n, int(h > 0), int(z > 0)] += 1
    return [[*j, v] for j, v in sorted(rows.items())]


def renew():
    # Allow one change of checkpoint when the later failure set is revealed.
    V = r.prices()
    rows = {}
    for mode in ("flip", "move", "reset"):
        x, y = np.nonzero(r.joined(mode))
        table = []
        for date in range(1, 15):
            L = V[:, :date].max(axis=1)
            U = V[:, date:].max(axis=1)
            for fee in (0, 1, 3, 7):
                # If the checkpoint changes it may only be installed at or after date.
                B = np.minimum(U, U[:, date:].min(axis=1)[:, None] + fee)
                post = np.zeros_like(B)
                np.maximum.at(post, x, B[y])
                T = np.maximum(L, post)
                single = int(T.max(axis=0).min())
                full = int(T.min(axis=1).max())
                two = np.minimum(T[:, r.PAIR[:, 0]], T[:, r.PAIR[:, 1]]).max(axis=0)
                table.append(
                    [
                        date,
                        fee,
                        single,
                        int(two.min()),
                        full,
                        r.PAIR[two.argmin()].tolist(),
                    ]
                )
        rows[mode] = table
    return rows


def route():
    p, rosters = r.sources()
    out = []
    for j, w in enumerate(rosters):
        A = r.Routes(p, w)
        U, _, R = r.supplies(A)
        need = {166, 45, 147, 78, 211, 84, 155, 22}
        suppliers = {i: [k for k, u in enumerate(U) if i in u] for i in sorted(need)}
        assert suppliers == {
            166: [36],
            45: [53, 54],
            147: [53],
            78: [74, 75],
            211: [75],
            84: [75],
            155: [36],
            22: [2, 36],
        }
        fresh = [sorted(u) for u in R if u & need]
        assert all(
            not u & need or len(u) == 1 or u in r.CUTS or u in ({22, 208}, {22, 162})
            for u in R
        )
        assert not any(A.unused.get(A.H[A.P[i]]) for i in [2, 36, 53, 54, 74, 75])
        cases = r.read("movement_backwards", 61)["owner"][j]["cases"]
        limits = []
        for (path, E, _, cost, C), (_, _, rules) in zip(
            r.read("firstvacancy")[j]["rows"], cases, strict=True
        ):
            assert set(C[-1]) & need == {155, 84}
            assert all(
                not (set(v) & set(C[-1])) or len(v) == 1 or v == [22, 162]
                for v in fresh
            )
            assert {2, 36, 53, 54, 74, 75} <= set(E)
            limits.append([max(z[-1], z[-1] + int(z[:3] == [1, 1, 1])) for z in rules])
        out.append([suppliers, fresh, limits])
    return out


def run():
    old = r.read("movement_classes", 61)
    assert old["census"][-1] == [57, 895042, 0]
    return {
        "lines": survey(12),
        "prior": old["census"][-1],
        "route": route(),
        "fees": renew(),
    }


if __name__ == "__main__":
    emit(run)

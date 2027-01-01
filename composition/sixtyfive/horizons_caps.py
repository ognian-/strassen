"""Larger chronological ternary caps, plus residual timing stress at both gains."""

from itertools import combinations, product

from ..sixtythree import horizons_bank as H
from ._write import emit


def antipode(x, y):
    return tuple(-(p + q) % 3 for p, q in zip(x, y, strict=True))


def sums(x, y):
    return tuple((p + q) % 3 for p, q in zip(x, y, strict=True))


def parabola():
    return [(x, y, (x * x + y * y) % 3) for x, y in product(range(3), repeat=2)]


def initial(n):
    C = parabola()
    if n == 4:
        return [(i, x, y, (-1) ** i * z % 3) for i in range(2) for x, y, z in C] + [
            (2, 0, 0, k) for k in (1, 2)
        ], None
    # Seek the most extra fibres with no third active line.
    rest = sorted(set(product(range(3), repeat=3)) - set(C))
    needs = {
        w: [(i, j) for i, j in combinations(range(9), 2) if antipode(C[i], C[j]) == w]
        for w in rest
    }
    best = []
    for mask in range(256):
        free = [
            w for w in rest if all((mask >> i ^ mask >> j) & 1 for i, j in needs[w])
        ]
        for k in range(len(free), len(best), -1):
            got = next(
                (
                    v
                    for v in combinations(free, k)
                    if not any(
                        antipode(x, y) in set(C) | set(v) for x, y in combinations(v, 2)
                    )
                ),
                None,
            )
            if got:
                best = got
                choose = mask
                break
    Q = [
        w + (x, y, (-1) ** (choose >> i & 1) * z % 3)
        for i, w in enumerate(C)
        for x, y, z in C
    ] + [w + (0, 0, k) for w in best for k in (1, 2)]
    return Q, [choose, best]


def frame(n, Q):
    # Seek a basis in the cap with all cyclic adjacent sums in the cap.
    for o in Q:
        offsets = [sums(x, antipode(o, (0,) * n)) for x in Q if x != o]
        pool = set(offsets)
        neighbours = {
            x: [
                y
                for y in offsets
                if sums(x, y) in pool
                or sums(antipode(x, (0,) * n), y) in pool
                or sums(x, antipode(y, (0,) * n)) in pool
            ]
            for x in offsets
        }

        def go(B, neighbours=neighbours):
            if len(B) == n:
                return B if B[0] in neighbours[B[-1]] else None
            for y in neighbours[B[-1]] if B else neighbours:
                if y in B or H.trank(B + [y]) <= len(B):
                    continue
                ans = go(B + [y])
                if ans:
                    return ans

        B = go([])
        if B:
            out = [
                x
                for x in product(range(3), repeat=n)
                if tuple(
                    sum(v * u for v, u in zip(x, col, strict=True)) % 3
                    for col in zip(*B, strict=True)
                )
                in pool
                or not any(x)
            ]
            assert len(out) == len(Q)
            return o, B, out
    raise AssertionError(n)


def guards(n, U):
    checks = [tuple(int(i == j) for i in range(n)) for j in range(-1, n)]
    end = [
        next(
            x
            for x in U
            if sum(x) % 3 != 1
            and {i for i, y in enumerate(x) if y} == {j % n, (j + 1) % n}
        )
        for j in range(-1, n - 1)
    ]
    assert set(end + checks) <= set(U)
    others = [x for x in U if x not in checks + end]
    # Index slots in their actual final update order.
    Y = others[len(others) % 2 :] + end
    k = len(Y)
    P = [y + ((1 - sum(y)) % 3,) for y in Y]
    if n == 4:
        # Force two compatible pivots when two requested trits die.
        from random import Random

        rng = Random(81)
        avail = {}
        for i, j in combinations(range(k), 2):
            V = set()
            for a, b in combinations(range(n + 1), 2):
                if (P[i][a] * P[j][b] - P[j][a] * P[i][b]) % 3:
                    V.update(u for u in range(k) if not P[u][a] and not P[u][b])
            avail[i, j] = V
        plans = []
        for choice in combinations(range(k - 4), k // 2 - 2):
            A = set(choice) | {k - 4, k - 2}
            if all(
                (i in A) != (j in A) or any((u in A) != (i in A) for u in V)
                for (i, j), V in avail.items()
            ):
                plans.append(tuple(sorted(A)))
        print("plans", len(plans), flush=True)
        for choice in plans:
            order = iter(choice)
            rest = iter(i for i in range(k) if i not in choice)
            perm = [next(order if i % 2 == 0 else rest) for i in range(k - 4)] + list(
                range(k - 4, k)
            )
            assert sorted(perm) == list(range(k))
            R = [P[i] for i in perm]
            for _ in range(24):
                loc = set(rng.sample(range(19), 9))
                side = [int(i not in loc) for i in range(19)]
                if all(
                    H.pick(E, t, R, side)
                    for E in combinations(range(19), 2)
                    for t in range(2)
                ):
                    break
            else:
                continue
            Y = [Y[i] for i in perm]
            P = R
            break
        else:
            return [k, "unresolved"]
    else:
        side = H.assign(k, n)
        side[k - 6], side[0] = 0, 1
    writes = [-1] * (n + 1)
    for j, y in enumerate(Y):
        targets = (
            [next(i for i, v in enumerate(y) if v)]
            if j != len(Y) - 1
            else [n - 2, n - 1, n]
        )
        assert any(P[j][v] for v in targets)
        for i in targets:
            writes[i] = j
    assert all(not P[j][i] for i, t in enumerate(writes) for j in range(t + 1, k))
    deaths = list(combinations(range(k + n + 1), 2))
    out = []
    for E, s in product(deaths, range(2)):
        piv = H.pick(E, s, P, side)
        if not piv:
            return [k, E, s]
        keep, d = piv
        out.append(
            [
                E,
                s,
                [i for i in range(k) if i not in keep],
                [i - k for i in keep if i >= k],
                d,
            ]
        )
    return {"size": k, "basis": Y, "side": side, "repairs": out}


def run():
    data = []
    for n in [4, 6]:
        Q, extra = initial(n)
        print(n, len(Q), extra, flush=True)
        assert not any(antipode(a, b) in Q for a, b in combinations(Q, 2))
        o, B, U = frame(n, Q)
        print(n, o, B, flush=True)
        result = guards(n, U)
        print(result["size"] if isinstance(result, dict) else result, flush=True)
        data.append([n, o, B, U, extra, result])
    return data


if __name__ == "__main__":
    emit(run)

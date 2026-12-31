"""One borrowed inversion, and one selected bit on partial Cartesian stocks."""

from collections import Counter
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven.rightsets import read
from ..fiftysix.toruslocks import Board, switch
from .rightsets_common import emit


def all_tuples():
    return list(product(range(4), range(2), range(2), range(2)))


def alternate(X, masks):
    fifth = {X & 0x55555555, X & 0xAAAAAAAA}
    for a, b in combinations(masks, 2):
        if not X & ~(a | b) and (X & a & b or X & a not in fifth):
            return a, b


def indices(x):
    while x:
        yield (x & -x).bit_length() - 1
        x &= x - 1


def marginal():
    old = read("gocstepmatrix", 59)["policies"]
    maxsets = []
    for kind in ("sorted", "fixed"):
        g, _, charges, policies, gross = old[kind]
        assert [j for j, t in enumerate(gross) if t == 2645120] == [g]
        assert charges[0] == 2645120 < charges[-1]
        for _, _, _, rows in policies:
            A = [x for x, _ in rows]
            assert len(A) == (30 if kind == "sorted" else 28)
            maxsets.append([x for x in A if all(x == y or x & y != x for y in A)])
    (M,) = set(map(tuple, maxsets))
    assert len(M) == 8
    groups = next(
        y["dual"]["groups"]
        for y in read("splitduals", 54)["cases"]
        if y["corners"] == "000"
    )
    R = [[t for _, t in a] for a in groups if len(a) > 1]
    Q = all_tuples()
    # Six tuples leave at most two differences in the three-bit cube.
    normals = {
        tuple(a[i - 2] * b[i - 1] - a[i - 1] * b[i - 2] for i in range(3))
        for a, b in combinations(product((-1, 0, 1), repeat=3), 2)
    } - {(0, 0, 0)}
    bounds = []
    for N in sorted(normals):

        def dot(t, n=N):
            return sum(a * b for a, b in zip(n, t, strict=True))

        offered = dot([v[1] for v in R[1:]])
        gains = {dot(z) for z in product(range(2), repeat=3)}
        possible = {
            sum(u * v for u, v in zip(R[0], z, strict=True))
            for z in product(gains, repeat=4)
        }
        margin = min(abs(offered - u) for u in possible)
        assert margin > 0
        bounds.append([N, offered, margin])
    examples = []
    for pop in [
        [
            (2, 14118),
            (13, 761),
            (15, 17906),
            (16, 6886),
            (23, 2173),
            (25, 4044),
            (31, 5880),
        ],
        [
            (3, 14118),
            (10, 10930),
            (12, 2632),
            (14, 5105),
            (21, 9059),
            (30, 2337),
            (31, 7587),
        ],
    ]:
        X = sum(1 << j for j, _ in pop)
        assert all(
            [sum(t for q, t in pop if Q[q][j] == s) for s in range(len(V))] == V
            for j, V in enumerate(R)
        )
        examples.append([pop, alternate(X, M)])
    assert examples[0][1] and not examples[1][1]
    # Two masks independent of the last coordinate can cover only if their
    # capacities sum to at least the mass of the full population.
    caps = []
    for x in M:
        costs = []
        for j, V in enumerate(R):
            costs.append(
                sum(
                    v
                    for a, v in enumerate(V)
                    if any(q[j] == a and x >> r & 1 for r, q in enumerate(Q))
                )
            )
        caps.append(min(costs))
    total = sum(R[0])
    residual = []
    for i, j in combinations(range(len(M)), 2):
        if caps[i] + caps[j] < total:
            continue
        X = M[i] | M[j]
        if X == 2**32 - 1:
            continue
        residual.append((i, j, X))
    tests = [
        [u, v]
        for u, v in combinations(range(32), 2)
        if all((1 << u | 1 << v) & ~X for i, j, X in residual)
    ]
    assert [5, 12] in tests
    # All maximal losing populations. Each has one controlling coordinate.
    losing = []
    for i, j, driver, first in [
        (0, 5, 0, 1),
        (1, 3, 3, 0),
        (1, 4, 1, 1),
        (1, 6, 0, 1),
        (2, 5, 3, 1),
        (3, 4, 3, 0),
        (3, 5, 3, 0),
        (3, 6, 3, 0),
    ]:
        mask = M[i] | M[j]
        live = [q for i, q in enumerate(Q) if mask >> i & 1]
        left = [
            [v - sum(t[j] == a for t in live) for a, v in enumerate(V)]
            for j, V in enumerate(R)
        ]
        counts = Counter(live)
        while sum(left[0]):
            cell = (
                first
                if left[driver][first]
                else next(j for j, v in enumerate(left[driver]) if v)
            )
            T = next(
                q
                for q in live
                if q[driver] == cell
                and all(row[x] for x, row in zip(q, left, strict=True))
            )
            amount = min(a[j] for a, j in zip(left, T, strict=True))
            for a, index in zip(left, T, strict=True):
                a[index] -= amount
            counts[T] += amount
        assert alternate(mask, M)
        losing.append([i, j, mask, sorted([Q.index(q), v] for q, v in counts.items())])
    for i, j, z in residual:
        assert any(z & ~mask == 0 for _, _, mask, _ in losing) or (i, j) == (4, 6)
    assert all(not (M[4] | M[6]) >> k & 1 for k, q in enumerate(Q) if q[1] == 0)
    # Minimum inclusion witnesses by adjoining a point from each missing set.
    family = {0}
    steps = []
    for _, _, mask, _ in losing:
        miss = (2**32 - 1) ^ mask
        cand = {s | 1 << j for s in family for j in indices(miss)}
        family = set()
        for v in sorted(cand, key=int.bit_count):
            if not any(w & v == w for w in family):
                family.add(v)
        steps.append(len(family))
    basis = sorted([list(indices(u)) for u in family], key=lambda t: (len(t), t))
    assert tests == [t for t in basis if len(t) == 2] and min(map(len, basis)) == 2
    return {
        "masks": M,
        "marginals": R,
        "normals": bounds,
        "examples": examples,
        "capacities": caps,
        "hitting": basis,
        "losing": losing,
        "steps": steps,
    }


def replay(b, I, J, w):
    P = b.order
    high = 0
    trace = []
    for j in w:
        x, y = P[j : j + 2]
        price, u, v, d = b.cross(P, j)
        enter = b.cut(P[:j])
        leave = enter ^ b.star[x] ^ b.star[y]
        restore = 24 + max(enter.bit_count(), leave.bit_count())
        high = max(high, price, restore)
        left = sum(1 << k for k in P[:j] if k < 16)
        right = sum(1 << (k - 16) for k in P[:j] if k >= 16)
        trace.append([j, x, y, price, restore, u, v, left, right, d])
        P = switch(P, j)
    T = list(b.order)
    T[I], T[J] = T[J], T[I]
    assert tuple(T) == P and b.endpoint(P) <= high
    return high, trace


def inversion(b, steps):
    P = b.order
    y, z = (P[i] for i in steps[:2])
    ranks = {x: j for j, x in enumerate(P)}
    cur = peak = 0
    for j in steps[2:]:
        u, v = P[j : j + 2]
        if y not in (u, v) and z not in (u, v):
            cur += 1 if ranks[u] < ranks[v] else -1
            peak = max(peak, cur)
        P = switch(P, j)
    assert not cur
    return peak


def search():
    b = Board()
    data = read("gocstepmatrix", 59)["pairs"]
    assert list(b.order) == data["orders"]
    gaps = [
        (i, j, H, L) for i, j, H, *_, L, last in data["rows"] if H > L and j > i + 1
    ]
    assert len(gaps) == 92
    assert sum(H == L for i, j, H, *_, L, last in data["rows"]) == 400
    rev = [
        b.order,
        *[[u, len(t), *t] for u, t in zip(b.star, b.moves, strict=True)],
        *gaps,
    ]
    payload = "".join(" ".join(map(str, row)) + "\n" for row in rev)
    with TemporaryDirectory() as d:
        path = Path(d) / "rail"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name("rightsets_rail.cpp")),
                "-o",
                str(path),
            ]
        )
        text = check_output([path], input=payload.encode()).splitlines()
    sheets = iter(text)
    results = []
    for i, j, H, L in gaps:
        trials = []
        v = None
        for h, k in product(range(L, H), range(3)):
            a, q, cap, K, n, *w = map(int, next(sheets).split())
            assert (i, j, h, k) == (a, q, cap, K)
            trials.append([h, k, n])
            if w:
                assert inversion(b, [i, j, *w]) == k
                price, T = replay(b, i, j, w)
                assert h == price and b.endpoint(b.order) <= price
                v = [k, h, w, T]
                break
        results.append([i, j, L, H, trials, v])
    assert not list(sheets)
    # Detour dates, not local script work.
    for i, j, goal, w in [
        (20, 23, 40, [20, 21, 22, 20, 21, 20, 21]),
        (
            0,
            18,
            44,
            [*range(17, -1, -1), *range(1, 11), 12, 11, 12, 13, 14, 15, 16, 17, 11],
        ),
    ]:
        h, T = replay(b, i, j, w)
        assert h == goal
        if not i:
            assert T[29][1:4] == [15, 8, 44]
            assert T[29][8] == T[30][8]
    return {"extension": results, "sync": T}


def run():
    return {"clients": marginal(), "swaps": search()}


if __name__ == "__main__":
    emit(run)

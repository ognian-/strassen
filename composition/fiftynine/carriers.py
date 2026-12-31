"""Different charges before and after the poll, and future guard memory."""

from ..fiftyeight._observations_guards import follow, words
from ..fortyseven.common import past


def density(t, u, h, unit):
    # All charges doubled so the positive-only dense bill is integral.
    O = past(54, "offers")
    D, L = O["early"], O["late"]
    sites = [x for x in range(15) if x != 5]
    t, u, h, m = [2 * x for x in (t, u, h, unit)]
    a, b = 9 * min(t, u), 9 * u
    assert 0 <= h <= min(13 * min(t, u) - b, 6 * m - b, (9 * m - b) // 3)
    response = {
        x: tuple(
            min(u * D[x][y] + m * L[j][y][end] for y in sites)
            for j, end in enumerate((4, 2))
        )
        for x in sites
    }
    assert response[4] == (0, b) and response[2] == (b, 0)
    assert min(response[j][0] for j in sites if j != 4) >= b
    assert min(L[0][j][4] for j in sites if j != 4) >= 6
    pre = []
    for s in (4, 2):
        ops = []
        for x in sites:
            price = t * D[s][x]
            ops.append((price + response[x][0], price + response[x][1], True))
        for y in sites:
            ops.append(
                (
                    a // 9 * D[s][y] + m * L[0][y][4],
                    a // 9 * D[s][y] + m * L[1][y][2],
                    False,
                )
            )
        pre.append(ops)
    out = []
    for positive in (0, 1):
        H = 0 if positive else h
        G = h - H
        old = [(0, 0)]
        table = []
        err = [0, 0]
        for n in range(1, 33):
            nxt = []
            for l in range(n + 1):
                y = old[min(l, n - 1)][0]
                z = old[l - 1][1] if l else -1000 * m
                row = tuple(
                    min(max(y + A + p * H, z + C + p * h) for A, C, p in ops)
                    for ops in pre
                )
                exact = min(
                    (9 * m + a) * l,
                    H * (n - 1) + (a + b + G) * l,
                    (H + b) * n + G * ((n + 1) // 2),
                )
                assert row == (exact, min(exact + a, (b + H) * n + G * (n // 2)))
                nxt.append(row)
                ideal = min(
                    (9 * m + a) * l, H * n + (a + b + G) * l, (H + b + G // 2) * n
                )
                assert ideal - 50 * m <= row[0] <= ideal + 10 * m
                err = [min(err[0], row[0] - ideal), max(err[1], row[0] - ideal)]
            old = nxt
            if n in (8, 16, 32):
                table.append([n, [x for x, _ in nxt]])
        out.append([positive, err, table])
    return {"charges": [t, u, h, m], "laws": out}


def guards():
    # Keep every family and both translated seams as controls.
    hist = past(58, "observations")["rights"]
    tested = []
    for f in (2, 3):
        A = words(5, f)
        B = words(5, f, guard=True)
        for h in (0, 1):
            mask = sum(
                1 << j
                for j in range(4**f)
                if all(
                    not (x & y & 1)
                    for x, y in zip(
                        [h] + [j >> (2 * k) & 3 for k in range(f - 1, 0, -1)],
                        [j >> (2 * k) & 3 for k in range(f - 1, -1, -1)],
                        strict=True,
                    )
                )
            )
            assert all(B[w] == A[w] & mask for w in A if w[-1] % 2 == h)
        tested.append(
            [
                f,
                len(set(A.values())),
                len(set(B.values())),
                len(set(zip(A.values(), B.values(), strict=True))),
                len({A[w] for w in A if not B[w]}),
            ]
        )
    # Positive one-component histories from last digit one.
    ends = []
    for n in range(3, 10):
        states = {(a, ((-4, 4),)) for a in range(4)}
        for j in range(n - 1):
            states = {
                (b, y)
                for a, x in states
                for b in range(4)
                if (y := follow(a, j, x, b, 4, 0))
            }
        count = 0
        for a, x in states:
            if a != 1 or not (0 < x[0][0] < 2**n):
                continue
            assert len(x) == 1 and all(not follow(a, n - 1, x, b, 4, 0) for b in (0, 2))
            count += 1
        L = {
            u for a, x in states if a == 1 for u, v in x if 0 < u < 2**n and u % 8 == 4
        }
        R = {
            u
            for a, x in states
            if a == 1
            for u, v in x
            if -(2**n) < u < 0 and u % 8 == 4
        }
        assert len(L) == len(R) == 2 ** (n - 3)
        ends.append([n, count, len(L), len(R)])
    follow.cache_clear()
    return {"past": [x[:10] for x in hist], "tests": tested, "ends": ends}


def run(times, inputs):
    return {
        "guard": guards(),
        "density": [
            density(*x)
            for x in [
                (1, 1, 1, 2),
                (4, 5, 1, 10),
                (5, 4, 1, 10),
                (5, 6, 1, 10),
                (3, 4, 3, 7 * 3),
                (0, 0, 0, 1),
            ]
        ],
    }

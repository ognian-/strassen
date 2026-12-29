"""Exact route prices for every dwell length at the first and reversed test lag."""

from ..fortyseven.common import get

REQUIRES = ("fourmarks",)


def lowered(h, R, D, loss):
    edges = [i for i in D if i in R and (i + h) % 16 in R]
    for j in range(16 if loss else 1):
        if all(loss and j in (i, (i + h) % 16) for i in edges):
            return j
    return None


def hidden(h, k, A, B, loss):
    data = []
    for n in (k - 1, k):
        R = set(range(n))
        bad = []
        dense = A if len(A) > len(B) else B
        for shift in range(16):
            u = {(i + shift) % 16 for i in dense}
            if n == k:
                assert lowered(h, R, u, loss) is None
            for other in range(16):
                D = {(i + shift) % 16 for i in A} ^ {(i + other) % 16 for i in B}
                j = lowered(h, R, D, loss)
                if j is not None:
                    bad.append([shift, other, j])
        assert bool(bad) == (n < k)
        data.append([len(bad), bad[:1]])
    return data


def anchored(h, D, loss):
    # For L nonpositive edges the furthest endpoint costs d(L-1)+1.
    # For R strictly positive ones it costs dR.
    result = []
    for L in range(17):
        for R in range(17 - L):
            if lowered(h, {i % 16 for i in range(-L + 1, R + 1)}, D, loss) is not None:
                continue
            left = max(0, L - 1)
            extra = int(L > 0)
            for x, y in ((2, 1), (1, 2), (2, 2)):
                result.append([x * left + y * R, x * extra, L, R, x, y])
    bounds = []
    for condition in (lambda x, y: x + y == 3, lambda x, y: x == y):
        rows = [p for p in result if condition(*p[-2:])]
        a = min(rows)
        assert all(2 * a[0] + a[1] <= 2 * p[0] + p[1] for p in rows)
        assert a[0] < 16 and 2 * a[0] + a[1] < 31
        bounds.append(a)
    return bounds


def run(times, inputs):
    panel = get("fourmarks", inputs)
    result = []
    for s, k in ((0, (7, 11)), (2, (11, 12))):
        T, _, masks, _ = panel[0]["readings"][s]
        h = T[2]
        A, B = [{i for i in range(16) if v >> i & 1} for v in masks]
        for loss in (0, 1):
            high = k[loss]
            cert = hidden(h, high, A, B, loss)
            lines = anchored(h, {(i + 1) % 16 for i in A ^ B}, loss)
            for row in panel[1:3]:
                d = row["size"] // 16
                items = row["readings"][s][3]
                assert items[loss][0][0] == lines[0][0] * d + lines[0][1]
                assert items[loss][1][1] == lines[1][0] * d + lines[1][1]
                assert items[loss + 2][0][0] == high * d
                assert items[loss + 2][1][1] == min(16, 2 * high) * d
            result.append([h, loss, high, cert, lines])
    return result

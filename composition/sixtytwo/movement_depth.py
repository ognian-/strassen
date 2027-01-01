"""One more level of free-oracle bounds. Each installed order has a distinct name."""

from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtyone import movement_follow as m
from ._write import emit


def solve(X):
    labels, B, W = m.data(X)
    assert len(labels) == 46 and len(W) == 5886 and W.max() * len(W) < 2**33
    b = B.astype(bool)
    # Every state after two tests. Lower child cost if the third probe is paid
    # and we give away all work beyond a fourth. Upper child cost if we stop there.
    M = np.ascontiguousarray(B.T)
    cuts = []

    def side(mask):
        z = W[mask]
        T = z.sum(0)
        n = len(z)
        assert n
        first = int(T.argmin())
        P = np.ascontiguousarray(M[mask].T)
        H = P @ z
        L = P.sum(1)
        R = T - H
        L0 = H.min(1)
        R0 = R.min(1)
        h = int((L0 + R0).argmin())
        cuts.append(
            [n, T[first], first, L0[h] + R0[h], labels[h], H[h].argmin(), R[h].argmin()]
        )
        return np.stack((L, L0, n - L, R0))

    tree = []
    keys = {}
    raw = []
    for mask in b:
        for X0 in (mask, ~mask):
            fixed = W[X0].sum(0)
            choices = []
            for j, x in zip(labels, b):
                a = X0 & x
                c = X0 & ~x
                if a.any() and c.any():
                    children = []
                    for P in [a, c]:
                        code = np.packbits(P).tobytes()
                        if code not in keys:
                            keys[code] = len(cuts)
                            raw.append(side(P))
                        children.append(keys[code])
                    choices.append([j, *children])
            tree.append([int(X0.sum()), int(fixed.min()), int(fixed.argmin()), choices])
    L, A, R, C = np.stack(raw, axis=1).astype(np.int64)
    size, stop, _, lower, *_ = np.array(cuts, dtype=np.int64).T

    def cost(rate, free):
        p, q = rate.numerator, rate.denominator
        if free:
            use = np.minimum(p * L, q * A) + np.minimum(p * R, q * C)
            probe = p * size + use.min(1)
        else:
            probe = p * size + q * lower
        values = np.minimum(q * stop, probe)

        def walk(v):
            n, c, j, k, lab, l, r = map(int, cuts[v])
            if values[v] == q * c:
                return [0, c, [j], j]
            if not free:
                return [n, k, [l, r], [lab, l, r]]
            u = use[v].argmin()
            m, t = n, 0
            for z, w in [(L, A), (R, C)]:
                if p * z[v, u] < q * w[v, u]:
                    m += int(z[v, u])
                else:
                    t += int(w[v, u])
            return [m, t, [], [labels[u], m - n]]

        def child(s):
            n, c, j, V = s
            value, t, a, h = min(
                (int(values[a] + values[h]) + p * n, t, a, h) for t, a, h in V
            )
            if value >= q * c:
                return [0, c, [j], j]
            x, y = walk(a), walk(h)
            return [n + x[0] + y[0], x[1] + y[1], x[2] + y[2], [t, x[3], y[3]]]

        result = []
        for i, j in enumerate(labels):
            x, y = [child(w) for w in tree[2 * i : 2 * i + 2]]
            reads = len(W) + x[0] + y[0]
            expense = x[1] + y[1]
            result.append(
                [
                    p * reads + q * expense,
                    j,
                    reads,
                    expense,
                    sorted(set(x[2] + y[2])),
                    [x[3], y[3]],
                ]
            )
        return sorted(result)

    out = {}
    for target, free in [("any", True), ("three", False)]:
        price = Fraction(145, 218)
        updates = []
        for _ in range(32):
            rows = cost(price, free)
            v, j, g, c, _s, _w = rows[0]
            updates.append([str(price), j, g, c])
            scaled = 14874 * price.denominator
            if v == scaled:
                break
            assert v < scaled
            price = Fraction(14874 - c, g)
        assert v == scaled
        out[target] = {
            "rate": str(price),
            "trace": updates,
            "policy": rows[0],
            "certificate": [[v - scaled, j] for v, j, *_ in rows],
        }
    out.update(
        states=len(cuts),
        fixed=int(W.sum(0).min()),
        events=[int(np.count_nonzero(W[:, j] > 500000)) for j in range(13)],
    )
    return out


def run():
    with TemporaryDirectory() as d:
        exe = Path(d) / "leaf"
        m.leaf.compile_source(exe)
        _, menu, pick = m.leaf.prepare(m.prior.read("movement_guard", 61))
        return solve(m.prior.measure(exe, pick, menu))


if __name__ == "__main__":
    emit(run)

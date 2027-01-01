"""Buying the first polarity after an unsigned run."""

from ..sixtyone.calibrations import old
from ..sixtyone.calibrationsflags import S, statistics
from ._write import emit


def quote(H, D, M):
    A = {}
    flat = []
    n = len(H)
    for t in reversed(range(n)):
        X = {}
        for (u, v), prior in H[t].items():
            j = (t - u - v) % 2

            def price(f, g, mode, A=A, t=t, j=j, u=u, v=v):
                stop = max(0, max(g * G - f * L for G, L, *_ in M))
                if t + 1 == n:
                    return stop
                return max(
                    stop, A[u + 1 - j, v + j][mode] + A[u, v][mode] - S * (f + g)
                )

            k = tuple(price(f, g, i) for i, (f, g) in enumerate(prior))
            f, g = map(sum, zip(*prior, strict=True))
            hide = price(f, g, 2)
            defer = price(f, g, 3)
            ask = sum(k) - S * (f + g)
            X[u, v] = (*k, hide, max(defer, ask))
            if (u, v) == (t, 0):
                # If only the all-stay history is allowed to buy, compare
                # with the best unsigned decision in every other branch.
                raw = A[t + 1, 0][2] + A[t, 0][2] - (f + g) * S if t + 1 < n else 0
                flat.append((hide, ask, raw))
        A = X
    a, b, c, d = A[0, 0]
    stop = max(0, max(G - L for G, L, *_ in M) * D)

    def score(w):
        return max(stop, w - 2 * S * D) // (2 * D) - S

    rows = []
    pure = 0
    for h, k, raw in flat:
        rows = [max(h, k), *[max(h, raw + w - pure) for w in rows]]
        pure = h
    runs = [score(w) for w in rows]
    return [score(a + b), score(c), score(d), score(a + b - 2 * S * D), runs]


def run():
    data = []
    for row in old(61, "calibrationsflags"):
        if row["x"] != 279496:
            continue
        X, Y, _, _, _, _, e, *_ = next(
            v for v in old(60, "calibrationsreset") if v[0] == 279496
        )
        H, D = statistics(X, Y, e, 32)
        for k, m, M, base in row["dates"]:
            z = quote(H, D, M)
            assert z[0] == base[0][0] + 1 and z[1] == base[1][0] + 1
            data.append([k, m, *z])
    return data


if __name__ == "__main__":
    emit(run)

"""LXVI. One unavailable paid permission chosen at the attempt."""

from ..sixtyfive.calibrationsmotion import S, old, statistics
from ._write import emit


def trial(H, D, M):
    A = {}
    cells = []
    for t in reversed(range(len(H))):
        X = {}
        for (u, v), prior in H[t].items():
            f, g = map(sum, zip(*prior, strict=True))
            fee = S * (f + g)

            def stop(p, q):
                return max([0, *[q * W - p * C for W, C, *_ in M]])

            halt = stop(f, g)
            informed = [stop(p, q) for p, q in prior]
            l = r = 0
            if t + 1 < len(H):
                j = (t - u - v) % 2
                B = A[u + 1 - j, v + j]
                C = A[u, v]
                l, r = B[2], C[2]
                for i, (p, q) in enumerate(prior):
                    informed[i] = max(informed[i], B[i] + C[i] - S * (p + q))
            X[u, v] = (*informed, len(cells) + 1)
            cells.append((1 << t, halt, sum(informed) - fee, fee, l, r))
        A = X
    start = max(0, max(W - C for W, C, *_ in M) * D)

    def evaluate(mask):
        best = [0]
        free = [0]
        paid = [0]
        for flag, stop, ask, fee, l, r in cells:
            ready = max(stop, best[l] + best[r] - fee)
            b = max(stop, free[l] + free[r] - fee)
            c = max(stop, paid[l] + paid[r] - fee)
            if flag & mask:
                b = max(b, min(ask, ready))
                c = max(c, min(ask, ready - fee))
                ready = max(ready, ask)
            best.append(ready)
            free.append(b)
            paid.append(c)
        return [max(start, W[-1] - 2 * S * D) for W in (best, free, paid)]

    mask = 2**32 - 1
    full = evaluate(mask)
    drops = [evaluate(mask ^ (1 << j)) for j in range(32)]
    need = [
        sum(1 << j for j, T in enumerate(drops) if T[i] < v) for i, v in enumerate(full)
    ]
    cover = [evaluate(t)[i] == full[i] for i, t in enumerate(need)]
    small = [evaluate((1 << n) - 1) for n in range(1, 5)]

    def score(V):
        return [z // (2 * D) - S for z in V]

    return [score(full), need, cover, list(map(score, small)), list(map(str, full))]


def run():
    cases = {v[0]: v for v in old(60, "calibrationsreset")}
    out = []
    for row in old(61, "calibrationsflags"):
        if not row["dates"]:
            continue
        x, y, *_ = cases[row["x"]]
        H, D = statistics(x, y, cases[x][6], 32)
        for k, m, M, _ in row["dates"]:
            V = trial(H, D, M)
            print(k, m, V[:4], flush=True)
            out.append([k, m, *V])
    return out


if __name__ == "__main__":
    emit(run)

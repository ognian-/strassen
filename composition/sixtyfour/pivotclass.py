"""Lift one odd triple on every possible residual direction of board 26."""

from collections import Counter, defaultdict

from ._write import emit
from .pivot26 import triples
from .pivotodd import inputs, past


def excluded(C, I, y, three, S):
    # Old coefficients are free, the odd extras are prescribed.
    piv = {}
    for i, c in enumerate(C):
        v = (
            [c[x] for x in I]
            + [2 * c[x] for x in S]
            + [y[i] - sum(c[x] for x in three)]
        )
        for _ in range(300):
            if not any(v):
                break
            j = next((k for k, x in enumerate(v) if x % 2), None)
            if j is None:
                v = [x // 2 for x in v]
                continue
            for h, u in piv.items():
                if v[h]:
                    v = [u[h] * x - v[h] * z for x, z in zip(v, u)]
            j = next((k for k, x in enumerate(v) if x % 2), None)
            if j is None:
                continue
            if j == len(v) - 1:
                return True
            piv[j] = v
            break
        else:
            raise ValueError("elimination limit")
    return False


def run():
    n, _H, _rows, _cols, C, I, y, avail = next(q for q in inputs() if q[0] == 26)
    _, (_, d, w, tags), _ = past(64, "pivotodd")[n]
    assert d == 3 and all(k == 7 for t, k, z, m, h in past(64, "pivot26")["ranks"])
    out = []
    raw = C.tolist()
    totals = Counter()
    for S in triples(tags, w):
        J = I + [avail[i] for i in S]
        B = C[:, J + avail] % 101
        for k in range(7):
            i = next(x for x in range(k, len(B)) if B[x, k])
            B[[i, k]] = B[[k, i]]
            B[k] = (B[k] * pow(int(B[k, k]), -1, 101)) % 101
            v = B[:, k].copy()
            v[k] = 0
            B = (B - v[:, None] * B[k]) % 101
        groups = defaultdict(list)
        for i, k in enumerate(avail):
            if i in S:
                continue
            u = B[7:, 7 + i]
            a = next((v for v in u if v), None)
            groups[
                tuple(u * pow(int(a), -1, 101) % 101) if a is not None else ()
            ].append(k)
        zeros = groups.pop((), [])
        residual = [zeros + v for v in groups.values() if len(zeros) + len(v) >= 3]
        three = J[4:]
        keep = []
        for r in residual:
            totals[len(r)] += 1
            if not excluded(raw, I, y.tolist(), three, three + r):
                keep.append(r)
        out.append([three, len(residual), keep])
    print(totals, sum(len(q) for t, n, q in out), flush=True)
    return out


if __name__ == "__main__":
    emit(run)

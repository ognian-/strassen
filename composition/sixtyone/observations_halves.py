"""Price of the affine type of the five singleton blocks."""

from functools import cache, reduce
from itertools import combinations, product
from operator import xor

from ..sixty.observations_spectra import audit, past, signvec, support, transfers
from .observations import emit

S = (0, 1, 2, 4, 8)


def groups(q):
    G = tuple(i for i in range(16) if i not in (*S, q))
    full = (1 << 10) - 1

    @cache
    def single(J):
        if not J:
            return (0, 100)
        t = [17, 17]
        a = [i for i in range(10) if J >> i & 1]
        z = [0] * 16
        for w in product((1, -1), repeat=len(a) - 1):
            k = w.count(-1) % 2
            for i, v in zip(a, (1, *w), strict=True):
                z[G[i]] = v
            t[k] = min(t[k], support(z))
        return t

    best = [16, 16]
    for first in range(full + 1):
        if first.bit_count() % 2:
            continue
        second = full ^ first
        while True:
            third = full ^ first ^ second
            if first <= second <= third and not second.bit_count() % 2:
                r = [single(X) for X in (first, second, third)]
                for a, b, c in product(range(2), repeat=3):
                    k = a ^ b ^ c
                    best[k] = min(best[k], r[0][a] + r[1][b] + r[2][c])
            if not second:
                break
            second = (second - 1) & (full ^ first)
    return best


def minimum(q, odd):
    # Each odd four-block has four Fourier signs with product -1.
    # An even block puts an unrestricted sign at one frequency.
    even = tuple(i for i in S if i not in odd)
    signed = (q, *odd)
    h = (1 << len(signed)) - 1

    @cache
    def bin_cost(active):
        best = {}
        for mask in range(h + 1):
            for signs in product((2, -2), repeat=len(active)):
                val = [0] * 16
                for j, i in enumerate(signed):
                    val[i] = 1 - 2 * (mask >> j & 1)
                for i, s in zip(active, signs, strict=True):
                    val[i] = s
                w = [
                    sum(
                        (-1 if (x & y).bit_count() % 2 else 1) * v
                        for y, v in enumerate(val)
                    )
                    for x in range(16)
                ]
                key = (mask, any(t % 4 for t in w))
                best[key] = min(best.get(key, 100), sum(t != 0 for t in w))
        return best

    minima = [100] * 2
    # Bin permutations preserve the feasible signed patterns for odd blocks.
    for slots in product(range(4), repeat=len(even)):
        if slots and (
            slots[0] != 0
            or any(slots[i] > max(slots[:i]) + 1 for i in range(1, len(slots)))
        ):
            continue
        state = {(0, False): 0}
        for j in range(4):
            hot = tuple(x for x, r in zip(even, slots, strict=True) if r == j)
            M = {}
            for (A, z), d in state.items():
                for (B, b), v in bin_cost(hot).items():
                    key = (A ^ B, z or b)
                    M[key] = min(M.get(key, 100), d + v)
            state = M
        for b in range(2):
            minima[b] = min(minima[b], state.get((h, bool(b)), 100))
    return [v if v <= 64 else None for v in minima]


def table():
    data = []
    for q in (3, 15):
        t = groups(q)
        cases = {}
        for n in (1, 3, 5):
            for A in combinations(S, n):
                key = f"{n},{len(set(A) & {0, 1, 2}) if q == 3 else 0},{int(reduce(xor, A) == q)}"
                if key not in cases:
                    cases[key] = minimum(q, A)
        data.append([q, t, cases])
    return data


def maps():
    G = sorted(set(range(16)) - set(S) - {15})
    T = transfers()["labels"]
    h = signvec(T[1], 21, 64)
    perm = past(59, "renewals")["spectra"]["permutation"]
    blocks = G[:9] + [15, G[-1], *S]
    assert sorted(blocks) == list(range(16))
    g = [x // 64 * 64 + 4 * blocks[(x % 64) // 4] + x % 4 for x in perm]
    z = [0] * 128
    for i, y in enumerate(g):
        z[y] = h[i % 64] * (1 if i < 64 else -1)
    for i in range(22, 42):
        r = min(g[i], g[i + 64])
        if z[r] != -z[60 + r % 4]:
            g[i], g[i + 64] = g[i + 64], g[i]
    for mask in range(1024):
        y = [0] * 16
        for k, r in enumerate(G):
            y[r] = z[4 * r] * (1 - 2 * (mask >> k & 1))
        if support(y) == 7:
            break
    for k, j in enumerate([i for i in range(11) if i != 9]):
        if mask >> k & 1:
            for i in (2 * j, 2 * j + 1, 2 * j + 42, 2 * j + 43):
                g[i], g[i + 64] = g[i + 64], g[i]
    z = g[:]
    for r in (0, 64):
        z[22 + r], z[25 + r] = z[25 + r], z[22 + r]
    data = []
    for P in [g, z]:
        assert sorted(P) == list(range(128))
        check = []
        for i, j, *_ in past(60, "observations_spectra")["exchange"]["obstruction"]:
            w = signvec(T[i], j, 64)
            a = [0] * 128
            for r, t in zip(P, w + [-v for v in w], strict=True):
                a[r] = t
            check.append([i, j, support(w), support(a)])
        out = audit(P)
        assert all(m in out["before_after"] for m in check)
        data.append([check, out])
    return data


def run():
    return {"bounds": table(), "demos": maps()}


if __name__ == "__main__":
    emit(run)

"""Exact projection counts and the last spurious jet of the completed Abel family."""

from collections import Counter


def height(N, r, nonsquares=True):
    j = N - 1 if nonsquares or N % 2 == 0 else N - 2
    return max(2 * N - 1, 1 + j + 2 * min(j, 2 * r))


def cases(q, N, r):
    # The counts of a in the closed residue class, by valuation k of a
    # and j of x=a+c^2 and the square class of its leading unit.
    def units(k):
        return (q - 1) * q ** (N - k - 1)

    w = Counter()
    for k in range(1, N):
        if k < 2 * r:
            for t in (True, False):
                w[k, k, t] += units(k) // 2
        if k > 2 * r:
            w[k, 2 * r, True] += units(k)
        if k == 2 * r:
            n = q ** (N - k - 1)
            w[k, k, True] += units(k) // 2 - n
            w[k, k, False] += units(k) // 2
            for j in range(k + 1, N):
                for t in (True, False):
                    w[k, j, t] += units(j) // 2
            w[k, N, False] += 1
    w[N, min(2 * r, N), 2 * r < N] += 1
    assert sum(w.values()) == q ** (N - 1)
    return w


def count(q, N, r, M):
    assert M >= N and q >= 3 and q % 2
    h = (M + 1) // 2
    total = 0
    for (k, j, square), n in cases(q, N, r).items():
        if j == N:
            stop = min(N, h, k + (N + 1) // 2)
            v = q ** (N - stop)
        elif k == N or 2 * k + j >= M:
            v = q ** max(0, N - h)
        elif j % 2 or not square:
            v = 0
        else:
            t = j // 2
            stop = min(N, M - k - t, N + k - t)
            v = 1 if k + t >= N else 2 * q ** (N - stop)
        total += v * n
    return total


def profile(q, N, r):
    M = height(N, r)
    v = [count(q, N, r, m) for m in range(N, M + 3)]
    assert v[-3] == v[-1] and (N == 1 or v[-4] > v[-3])
    assert v == sorted(v, reverse=True)
    return {
        "q": q,
        "N": N,
        "contact": r,
        "stop": M,
        "arc": v[-1],
        "initial": v[0],
        "distinct": len(set(v)),
        "through_stop": v[:-2],
    }


def run(times, inputs):
    # q may be a nonprime residue field. Contact N gives the same
    # N-digit data as the exact cusp, including every projected count.
    cases = []
    for q in (3, 5, 7, 9, 25):
        for n in range(1, 21):
            for r in range((n + 1) // 2 + 1):
                p = profile(q, n, r)
                if r == 0:
                    assert p["arc"] == 2 * q ** (n - 1) - 1
                cases.append(p)
    stress = [profile(7, 50, r) for r in (0, 10, 12, 13, 16, 24, 25)]
    return {
        "cases": len(cases),
        "last_false": sum(p["initial"] > p["arc"] for p in cases),
        "sample": [p for p in cases if p["q"] == 5 and p["N"] in (5, 8, 12)],
        "stress": stress,
    }

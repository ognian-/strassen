"""First Walsh coordinates sharpen a repeated-question lower bound at odd population."""

from ..fortyseven.common import get

REQUIRES = ("causalcode",)


def limit(n, N):
    assert N > 1 and N % 2
    m = 1 << n
    q = max(1, ((n + 2) * N - 1) // m)
    before = q
    while (defect := (q + 1) * m - (n + 2) * N) < n or (defect == n and n > q + 1):
        q += 1
    return before, q


def check(n, words, q):
    N = len(words)
    assert q >= 1 and N % 2
    x = [words.count(w) for w in range(1 << n)]
    defects = [
        q + 1 - 2 * v - sum(x[j ^ (1 << k)] for k in range(n)) for j, v in enumerate(x)
    ]
    assert min(defects) >= 0 and sum(defects) == (q + 1) * (1 << n) - (n + 2) * N

    def coefficient(v, k):
        return sum((-1 if j >> k & 1 else 1) * z for j, z in enumerate(v))

    harmonics = []
    for k in range(n):
        a, b = coefficient(x, k), coefficient(defects, k)
        assert b == -n * a and a % 2 and sum(defects) >= abs(b)
        harmonics.append([a, b])
    assert limit(n, N)[1] == q
    return [n, *limit(n, N), x, defects, harmonics]


def run(times, inputs):
    z = get("causalcode", inputs)
    full = z["windows"][0]
    assert full[:2] == [0, 1]
    result = []
    for n, (_, (q, words)) in enumerate(full[2][:-1]):
        result.append(check(n, words, q))
    # Scan ordinary odd-size populations for which the simple count
    # falls below the harmonic bound. These are lower bounds only.
    changed = []
    for n in range(1, 8):
        changed.append(
            [
                n,
                [
                    [N, *limit(n, N)]
                    for N in range(3, 80, 2)
                    if limit(n, N)[0] != limit(n, N)[1] and (n + 1) * N > 1 << n
                ],
            ]
        )
    return {"charges": result, "gaps": changed}

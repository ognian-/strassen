"""Exchange in a list of rank plus one. Replay integer readback after each swap."""

from math import gcd
from pathlib import Path
from subprocess import check_call

import gmpy2 as gm

from ._puncture import readings, solve


def native(root, detour=False):
    exe = Path(root) / ("barrier" if detour else "descend")
    check_call(
        [
            "g++",
            "-std=c++17",
            "-O3",
            "-Wall",
            "-Wextra",
            Path(__file__).with_name("_barrier.cpp" if detour else "_descent.cpp"),
            "-lgmpxx",
            "-lgmp",
            "-o",
            exe,
        ]
    )
    return exe


def initial(p, record):
    W, base, extra, Q, t, d = readings(p)
    j, w, u = record["population"]["finalists"][0][:3]
    assert record["extra"] == extra and record["base"] == base
    n = len(base)
    values = list(solve(Q, t, d, [j, w, u]))
    _, g = values.pop()
    C = [v for _, v in values]
    old = base + [extra[u]]
    old[j] = extra[w]
    new = []
    coeff = []
    for i, c in zip([*extra, base[j]], C[n:], strict=True):
        if i not in old:
            new.append(i)
            coeff.append(c)
    assert sorted(old + new) == list(range(len(W)))
    return W, old, new, g, coeff, C[:n]


def encode(g, C, cap):
    lines = [f"{len(g)} {len(C)} {cap}"]
    for row in [g, *C]:
        lines.append(" ".join(map(str, row)))
    return ("\n".join(lines) + "\n").encode()


def change(g, C, i, j):
    """Replace slot j with outside row i. All rows may also include targets."""
    c = C[i]
    G = abs(g[j])
    if not G:
        assert abs(c[j]) == 1
        C[i] = [int(t == j) for t in range(len(g))]
        for k, b in enumerate(C):
            v = b[j] * c[j]
            C[k] = [a - v * u for a, u in zip(b, c, strict=True)]
            C[k][j] = v
        return g
    assert G > 1 and gcd(c[j], G) == 1
    inv = gm.invert(c[j], G)
    assert len(c) == len(g)
    f = [g[j] * a - c[j] * b for a, b in zip(c, g, strict=True)]
    f[j] = -g[j]
    t = max(range(len(g)), key=lambda k: abs(f[k]))
    v = [0] * len(g)
    v[j] = 1
    C[i] = v
    for k, b in enumerate(C):
        x = b[j] * inv % G
        z = (b[j] - x * c[j]) // g[j]
        p = [a - x * u - z * w for a, u, w in zip(b, c, g, strict=True)]
        assert p[j] == 0
        p[j] = x
        q = (p[t] + abs(f[t]) // 2) // abs(f[t])
        if f[t] < 0:
            q = -q
        C[k] = [a - q * u for a, u in zip(p, f, strict=True)]
        assert 2 * abs(C[k][t]) <= abs(f[t])
    return f


def measure(g, C):
    """Exact minimum per target by a convex walk through the free relation."""

    def minimized(c):
        def norms(x):
            z = list(map(abs, (a + x * b for a, b in zip(c, g, strict=True))))
            return max(z), sum(z)

        at = norms(0)
        left = norms(-1)
        right = norms(1)
        result = []
        for h in range(2):
            s = -1 if left[h] < right[h] else 1
            q = -1
            f = at[h]
            for t in range(1, 10000):
                curr = norms(s * t)[h]
                if curr >= f:
                    q = t - 1
                    break
                f = curr
            assert q >= 0
            result.append(f)
        return tuple(result)

    pairs = [minimized(c) for c in C]
    return [int(max(v[0] for v in pairs)), int(sum(v[1] for v in pairs))]

"""Separate physical two-axis insertions from abstract integral pair relations."""

import json
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from subprocess import run as compile_cpp
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from . import _signed as sign


def rank(n, d):
    """Count summable unordered pairs and check the one-letter image at two."""
    F = [f[:n] for f in sign.F if not any(f[n:])]
    idx = {v: j for j, v in enumerate(F)}
    pairs = []
    keys = {}
    for i, j in combinations(range(len(F)), 2):
        k = idx.get(tuple(a + b for a, b in zip(F[i], F[j])))
        if k is None:
            continue
        pairs.append((i, j, k))
        bits = 1 << i | 1 << j | 1 << (len(F) + k)
        while bits:
            r = bits.bit_length() - 1
            if r not in keys:
                keys[r] = bits
                break
            bits ^= keys[r]
    h = n * n
    q = len(pairs) // 2
    assert q * 2 == len(pairs) and h * 2 == len(F)
    assert set(idx) == {F[k] for _, _, k in pairs}
    single = 4 * h - n - 1
    if n >= 4:
        assert len(keys) == single
    N = 2 * d * q * h ** (d - 1)
    r = 4 * h**d - n**d - 1
    return [
        n,
        d,
        q,
        len(keys),
        N,
        N - r if n >= 4 else None,
        d * (q * 2 - single) * h ** (d - 1) if n >= 4 else None,
    ]


def pair():
    t = [[-5, -7], [-2, 4]]
    return minmax(sign.pack([*t, [-4, 8]]), sign.pack([*t, [4, 7]])) + (
        sign.pack([*t, [7, 8]]),
    )


def minmax(a, b):
    return min(a, b), max(a, b)


MIDPOINT = sign.pack([[-5, -7], [-1, -4], [-7, -8]])


def payload(params, X, Z, mid=False):
    i, n, x, y, u = X[0]
    assert (i, n) == (1, 2)
    a, b, p = pair()
    assert sign.axis(a, b, p) == 2 and sign.ledger(X)[a, b, p] == -1
    if mid:
        assert (
            sum(
                w
                for (x0, y0, u0), w in sign.ledger(X).items()
                if u0 == MIDPOINT and sign.axis(x0, y0, u0) == 2
            )
            != 0
        )
        a = MIDPOINT
    live, protected, T = params
    lines = [[len(s), *s] for s in (live, protected)]
    lines.extend([[i, x, y, u], *T, *sign.F, [int(mid), a, b]])
    for r in range(2):

        def restrict(h, r=r):
            return [z for z in h if sign.factor(z, r) == sign.factor(a, r)]

        for j, (k, h, m) in enumerate(Z[1:], 1):
            t = sign.sides(T[k])[0]
            s = restrict(h)
            d = restrict(m)
            assert len(s) + len(d) <= 9
            lines.append(
                [j, r, t[0], t[1] if len(t) == 2 else -1, len(s), len(d), *s, *d]
            )
    return "".join(" ".join(map(str, row)) + "\n" for row in lines)


def proof(work, entry, i, X, mid=False):
    params = sign.from_inputs(entry, i)
    Z = sign.history(*params, X)["slots"]
    out = check_output([work], input=payload(params, X, Z, mid), text=True).splitlines()
    rows = []
    for s in out[:-1]:
        t, *z = s.split()
        assert t == "closed"
        rows.append(list(map(int, z)))
    if out[-1] != "done":
        t, j, g = out[-1].split()
        assert t == "conflict"
        return {"inconclusive": [int(j), int(g)]}
    return {
        "roots": 2 * (len(Z) - 1),
        "components": len(rows),
        "states": sum(q[2] for q in rows),
        "arcs": sum(q[3] for q in rows),
        "used": [q for q in rows if q[4]],
    }


def partners(entry, X):
    """Correct every observation on the selected operand using small insertions."""
    p = Path(__file__).with_name("_operand.json")
    u = sign.pack([[-5, -7], [-4, -6], [-4, -7]])

    def look(W):
        return {x ^ y ^ u: v for (x, y, z), v in sign.ledger(W).items() if u in (x, y)}

    params = sign.from_inputs(entry, 506)
    W = list(X)
    A = {}
    certificate = []
    for i, ops in json.loads(p.read_text()):
        # File is in reverse order of insertion points.
        V = [(X[i][0], *row) for row in ops]
        W[i:i] = V
        A = {j + len(V): k + len(V) for j, k in A.items()}
        A[i] = i + len(V)
        q = look(V)
        (x,) = (r for r in q if q[r] == 1)
        (y,) = (r for r in q if q[r] == -1)
        assert q == {x: 1, y: -1}
        certificate.append([i, x, y, len(V)])
    proof = sign.history(*params, W, A)
    assert proof["terminal"] == sign.history(*params, X)["terminal"]
    assert all(len(q[-1]) <= 2 for q in proof["records"])
    assert sign.ledger(W) and not look(W) and look(X) == {2955065: 1, 2869817: -1}
    return {"operand": u, "transfers": certificate, "remaining": len(sign.ledger(W))}


def run(times, inputs):
    result = get("stock", inputs)
    S = sign.source()
    with TemporaryDirectory() as tmp:
        work = str(Path(tmp) / "axis")
        compile_cpp(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                work,
            ],
            check=True,
        )
        checks = {
            k: proof(work, result["inputs"], int(k), S[int(k)]) for k in result["cases"]
        }
        second = proof(work, result["inputs"], 539, S[539], True)
    assert "inconclusive" not in second
    inconclusive = [k for k, q in checks.items() if "inconclusive" in q]
    assert list(map(int, inconclusive)) == [506, 539, 540, 541]
    assert all("two" not in result["cases"][k] for k in checks if k not in inconclusive)
    return {
        "ranks": [rank(n, 3) for n in range(3, 10)],
        "pair": pair(),
        "projection": checks,
        "word539": {"midpoint": MIDPOINT, "closure": second},
        "excluded": len(checks) - len(inconclusive) + 1,
        "operand506": partners(result["inputs"], S[506]),
    }

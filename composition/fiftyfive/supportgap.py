"""One, two and three top-axis edits on actual shortcut signs."""

from collections import Counter
from functools import cache
from itertools import combinations

import numpy as np

from ..fiftyfour.common import past
from ..fiftyfour.graywords import parity, walsh
from ..fiftyfour.separations import axis, opposite
from ..liv_pilot.codes import channel


def stars(h):
    n = len(h)
    H = walsh(h.copy())
    assert (H % 4 == 2).all()
    z = (np.abs(H) == 2) * np.sign(H)
    v = (np.abs(H) == 6) * np.sign(H)
    Z, V, A = map(walsh, [z.copy(), v.copy(), np.abs(v) - np.abs(z)])
    r = (np.count_nonzero(z) + h * Z) // 2
    old = r.max()
    best = (0,)
    ext = (0,)
    for a, b in combinations(range(n.bit_length() - 1), 2):
        p, q = 1 << a, 1 << b
        x = np.arange(n)
        u, t = x ^ p, x ^ q
        s = h * h[u]
        j = h * h[t]

        def cut(B, m, s=s, j=j, u=u, t=t, x=x, p=p, q=q):
            return B + m * (s * B[u] + j * B[t]) + s * j * B[x ^ p ^ q]

        C = A[0] + s * A[p] + j * A[q] + s * j * A[p ^ q]
        g = 8 * r + C + h * (cut(V, 1) - cut(Z, 1) - 2 * cut(Z, -1))
        assert not np.any(g % 8)
        m = int(g.argmax())
        if int(g[m]) > best[0] * 8:
            best = (int(g[m] // 8), m, p, q)
        y = np.where((r == old) | (r[u] == old) | (r[t] == old), g, -8)
        m = int(y.argmax())
        if int(y[m]) > ext[0] * 8:
            ext = (int(y[m] // 8), m, p, q)
    for result in (best, ext):
        if len(result) == 1:
            continue
        a, b, c, d = result
        u = h.copy()
        u[[b, b ^ c, b ^ d]] *= -1
        assert n - np.count_nonzero(walsh(u)) == a
    return [int(old), int(r.argmax()), best, ext]


def parity_rows(k):
    n = 2 ** (k - 1)
    h = 1 - 2 * (parity(k)[:n] >> (k - 1))
    return stars(h)


@cache
def boundary(d, n):
    if not d:
        return 0
    m = 2 ** (d - 1)
    return min(
        boundary(d - 1, j) + boundary(d - 1, n - j) + abs(2 * j - n)
        for j in range(max(0, n - m), min(n, m) + 1)
    )


def small():
    ans = []
    for k in range(5, 9):
        m = 2 ** (k - 1)
        low = min(boundary(k - 1, n) for n in range(3, m - 2, 2))
        assert low == 3 * k - 7
        opts = []
        for n in range(1, m // 2):
            if k * (m - 2 * n) ** 2 < m * (m - 4 * k + 12):
                continue
            extra = 2 * (boundary(k - 1, n) - n)
            if extra < 4 * k - 10:
                opts.append((n, extra))
        ans.append([k, low, opts])
    return ans


def transfers():
    programs = {}
    for schedule in ("01133454430", "01022313324"):
        names = channel(schedule)[0]
        programs[schedule] = {m: format(x, "011b") for m, x in names.items()}
        assert all(names[63 - m] + x == 2047 for m, x in names.items())
    tape = [t for row in past(54, "balanced")["tape"] for t in row]
    assert len(tape) == 56
    exchange = {}
    for i in range(1, 9):
        z = i
        w = []
        for t in tape:
            digit, z = axis(z, t)
            if digit:
                w.append(str(digit - 1))
        assert len(w) == 42 and z == i
        exchange[i] = "".join(w)
    assert all(
        int(exchange[i], 2) + int(exchange[opposite(i)], 2) == 2**42 - 1
        for i in exchange
    )
    programs["labels"] = exchange
    return programs


def paircost(h):
    n = len(h)
    H = walsh(h.copy())
    initial = int(np.count_nonzero(H))
    best = initial
    witness = None
    for z in range(n.bit_length() - 1):
        p = 1 << z
        for i in range(n):
            if i & p:
                continue
            v = h.copy()
            v[i] *= -1
            v[i ^ p] *= -1
            count = int(np.count_nonzero(walsh(v)))
            if count < best:
                best = count
                witness = [i, p]
    return initial, best, witness


@cache
def costs(bits):
    h = np.array([1 - 2 * int(z) for z in bits])
    if bits.count("1") % 2:
        best, i, u, _ = stars(h)
        return ["odd", len(h), len(h) - best, len(h) - u[0], i, u[1:]]
    prev, low, z = paircost(h)
    return ["even", prev, prev, low, z]


def words(cyclic):
    result = []
    for name, p in transfers().items():
        tally = Counter()
        examples = {}
        shifts = set()
        for i, w in p.items():
            n = 64 if cyclic else 2 ** (len(w).bit_length() - 1)
            for j in range(len(w) if cyclic else len(w) - n + 1):
                s = (w * 7)[j : j + n]
                a = costs(s)
                shifts.add(s)
                key = f"{a[0]}-{int(a[3] < a[2])}"
                tally[key] += 1
                examples.setdefault(key, [i, j, a])
        result.append([name, len(shifts), dict(tally), examples])
    return result


def run(times, inputs):
    z = []
    for k in range(3, 21):
        row = parity_rows(k)
        assert row[0] == past(54, "graywords")["rows"][k - 3][3]
        z.append([k, *row])
    return {"small": small(), "parity": z, "transfer": words(True), "raw": words(False)}

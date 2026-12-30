"""Read the same pole decision after an erased preorder entry has advanced."""

from functools import cache

import numpy as np

from ..fiftyfive.polechoice import BITS, I, J, code, scan, tables
from ..fiftyfour.polecuts import SENSORS, labels, lists
from ..fortyseven.common import past


def decode(s):
    if s[0] == "0":
        return int(s[1]), s[2:]
    t, v = decode(s[7:])
    u, w = decode(v)
    return (int(s[1:7], 2), t, u), w


def names(T, root, X):
    # Reinstall every node preserving both child populations up to reversal.
    def go(t, x, p, q):
        if isinstance(t, int):
            return ["0" + str(t)]
        j, a, b = t
        m = T[j][p.count(j)] & x
        V = []
        for i, F in enumerate(T):
            z = F[q.count(i)] & x
            if z not in (m, m ^ x):
                continue
            left = go(a, x ^ m, p + (j,), q + (i,))
            if not left:
                continue
            right = go(b, m, p + (j,), q + (i,))
            V.extend(
                f"1{i:06b}" + (l + r if z == m else r + l) for l in left for r in right
            )
        return V

    return sorted(set(go(root, X, (), ())))


def record(T, a, b):
    @cache
    def recover(x, y, p, d):
        # Return length and code of shortest storage within d suffix reads.
        if not x or not y:
            return 2, "01" if y else "00"
        if not d:
            return None
        best = None
        for j, f in enumerate(T):
            w = f[p.count(j)]
            u = x & w
            v = y & w
            if (not u and v == y) or (not v and u == x):
                return 11, f"1{j:06b}" + ("0100" if u else "0001")
            if d == 1:
                continue
            if (not (u | v) or (u == x and v == y)) and all(
                (z & (x | y)) in (0, x | y) for z in f[p.count(j) + 1 : p.count(j) + d]
            ):
                continue
            q = tuple(sorted(p + (j,)))
            t = recover(u, v, q, d - 1)
            if t:
                z = recover(x ^ u, y ^ v, q, d - 1)
                if z:
                    ans = (7 + t[0] + z[0], f"1{j:06b}" + z[1] + t[1])
                    if best is None or ans < best:
                        best = ans
        return best

    def report(s):
        root, tail = decode(s)
        assert not tail
        out = []

        def check(t, x, y, p):
            if isinstance(t, int):
                assert not x if t else not y
                return
            j, l, r = t
            w = T[j][p.count(j)]
            check(l, x & ~w, y & ~w, p + (j,))
            check(r, x & w, y & w, p + (j,))

        def visit(t, x, y, p):
            if isinstance(t, int):
                return
            j, l, r = t
            w = T[j][p.count(j)]
            q = p + (j,)
            d = 4 - len(q)
            best = recover(x, y, tuple(sorted(q)), d)
            if best:
                tr, tail = decode(best[1])
                assert not tail and best[0] == len(best[1])
                check(tr, x, y, q)
            out.append([j, len(q), x.bit_count() + y.bit_count(), best])
            visit(l, x & ~w, y & ~w, q)
            visit(r, x & w, y & w, q)

        check(root, a, b, ())
        visit(root, a, b, ())
        return out

    return report, recover.cache_clear


def evaluate(R, T, which, plans):
    u, v, z = (R[i] >> (BITS - 2) for i in [J, I, 0])
    b = u > v if which == "A" else z > u
    x, y = code(~b), code(b)
    report, clear = record(T, x, y)
    ans = []
    for a, c, fee, heads, count, s in plans:
        root, tail = decode(s)
        assert not tail
        variants = names(T, root, x | y)
        assert len(variants) == count, (len(variants), count)
        for t in variants:
            L = scan(t, T, x, y)
            assert [sum(d * h for f, d, h in L if f == i) for i in (0, 1)] == [
                a,
                c,
            ] and len(t) == fee
            lost = report(t)
            ans.append([a, c, fee, t, sum(bool(z[-1]) for z in lost), lost])
    clear()
    return ans


def run(times=None, inputs=None):
    X = lists(6)
    R = np.array([labels(X, j, k)[0] for j, k in SENSORS], dtype=np.int64)
    T = tables(R, 5)
    results = past(56, "poleprices")["results"]
    return {k: evaluate(R, T, k, results[j]["plans"]) for k, j in [("A", 0), ("C", 5)]}

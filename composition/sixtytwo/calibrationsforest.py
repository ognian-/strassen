"""LXI repair trees after an externally insured first read. Enumerator from LX."""

from collections import Counter
from functools import cache

from ..fiftyfive.polechoice import I, J, code
from ..fiftynine.gainsieve import registers
from ..fortyseven.common import past
from ._write import emit


def census(T, X, Y, archive):
    # Records of first bits used only as a necessary filter for a final read.
    count = (X | Y).bit_length()
    probe = [0] * count
    for j, L in enumerate(T):
        for i, k in enumerate(L[0].to_bytes((count + 7) // 8, "little")):
            while k:
                z = (k & -k).bit_length() - 1
                probe[8 * i + z] |= 1 << j
                k &= k - 1

    def trials(S):
        x, y, p = S
        for j, L in enumerate(T):
            z = L[p.count(j)]
            q = tuple(sorted((*p, j)))
            u = x & z
            v = y & z
            yield j, (x ^ u, y ^ v, q), (u, v, q)

    def splits(S):
        x, y, p = S
        assert x and y
        a, b = probe[x.bit_length() - 1], probe[y.bit_length() - 1]
        cand = a ^ b
        cand &= b ^ probe[(x & -x).bit_length() - 1]
        cand &= a ^ probe[(y & -y).bit_length() - 1]
        for j in p:
            cand |= 1 << j
        while cand:
            j = (cand & -cand).bit_length() - 1
            cand &= cand - 1
            z = T[j][p.count(j)]
            u = x & z
            if u and u != x:
                continue
            v = y & z
            if (not u and v == y) or (not v and u == x):
                yield f"1{j:06b}" + ("0100" if u else "0001")

    def best(S):
        x, y, p = S
        if not x or not y:
            return "01" if y else "00"
        if len(p) == 3:
            return next(splits(S), None)
        return least(S)

    @cache
    def least(S):
        w = next(splits(S), None)
        if w:
            return w
        for j, L, R in trials(S):
            r = best(R)
            if r and (l := best(L)):
                v = f"1{j:06b}" + l + r
                w = min(w or v, v, key=lambda a: (len(a), a))
        return w

    states = []

    @cache
    def repair(S):
        s = best(S)
        if not s:
            return -1
        H = frozenset(splits(S)) if len(s) == 11 else frozenset()
        r = len(states)
        states.append((S, s, H))
        return r

    def subtree(S):
        x, y, p = S
        if not x or not y:
            return [((0, 0, ()), 1, "01" if y else "00")]
        if len(p) == 3:
            words = list(splits(S))
            return (
                [(((x | y).bit_count(), 0, ()), len(words), words[0])] if words else []
            )
        return inner(S)

    @cache
    def inner(S):
        x, y, _p = S
        n = (x | y).bit_count()
        counts = Counter()
        first = {}
        for j, L, R in trials(S):
            if not (v := subtree(R)) or not (u := subtree(L)):
                continue
            t = repair((x, y, L[2]))
            w = (t,) if t >= 0 else ()
            for (a, b, f), m, l in u:
                for (A, B, F), M, r in v:
                    s = f"1{j:06b}" + l + r
                    key = (len(s), a + A + n, b + B + n * bool(w), w + f + F)
                    counts[key] += m * M
                    first[key] = min(first.get(key, s), s)
        # Keep distinct word lengths in separate records.
        return tuple((key[1:], m, first[key]) for key, m in counts.items())

    clean = subtree((X, Y, ()))
    inner.cache_clear()
    least.cache_clear()
    repair.cache_clear()
    assert sum(m for _, m, _ in clean) == archive["total"]

    def tail(S):
        # A child may be pure in just one invocation, so test all together.
        if not any(x for x, y, p in S):
            return "01"
        if not any(y for x, y, p in S):
            return "00"
        for j, L in enumerate(T):
            z = [L[p.count(j)] for x, y, p in S]
            if all(not x & w and not y & ~w for (x, y, _), w in zip(S, z, strict=True)):
                return f"1{j:06b}0001"
            if all(not y & w and not x & ~w for (x, y, _), w in zip(S, z, strict=True)):
                return f"1{j:06b}0100"

    @cache
    def common(B):
        if len(B) == 1:
            return states[B[0]][1]
        opts = set.intersection(*(set(states[t][2]) for t in B))
        if opts:
            return min(opts)
        if max(len(states[t][0][2]) for t in B) > 2:
            return None
        if max(len(states[t][1]) for t in B) > 29:
            return None
        choice = None
        S = [states[t][0] for t in B]
        for rows in zip(*(trials(s) for s in S), strict=True):
            l = tail([r[1] for r in rows])
            if l and (h := tail([r[2] for r in rows])):
                v = f"1{rows[0][0]:06b}" + l + h
                choice = min(choice or v, v, key=lambda w: (len(w), w))
        return choice

    @cache
    def books(B, tied):
        if not B:
            return ((0, 0, ()),)
        rows = {}
        for mask in range(1, 1 << len(B), 2):
            C = tuple(t for i, t in enumerate(B) if mask >> i & 1)
            w = common(C)
            if not w or (tied and any(len(states[t][1]) != len(w) for t in C)):
                continue
            R = tuple(t for i, t in enumerate(B) if not mask >> i & 1)
            cnt = mask.bit_count()
            for k, val, plan in books(R, tied):
                joint = tuple((w, i) for i in range(len(B)) if mask >> i & 1)
                other = [i for i in range(len(B)) if not mask >> i & 1]
                rest = tuple((doc, other[i]) for doc, i in plan)
                assert cnt + len(rest) == len(B)
                record = (k + 1, val + len(w), joint + rest)
                rows[k + 1] = min(record, rows.get(k + 1, record))
        return tuple(sorted(rows.values()))

    def quote(P, B, tied):
        return min(
            (v + P * k.bit_length() + P.bit_length(), sorted(plan, key=lambda r: r[1]))
            for k, v, plan in books(B, tied)
        )

    hist = Counter()
    witness = {}
    for (_, _, F), m, s in clean:
        P = (len(s) - 2) // 9
        root = max([0] + [len(states[t][1]) for t in F if len(states[t][0][2]) == 1])
        A = tuple(t for t in F if len(states[t][0][2]) > 1)
        V = [tuple(t for t in A if len(states[t][0][2]) == j) for j in (2, 3)]

        def deploy(B, P=P):
            if not B:
                return (P, [])
            return min(
                (
                    P + sum(len(states[t][1]) for t in B),
                    [(states[t][1], i) for i, t in enumerate(B)],
                ),
                quote(P, B, False),
            )

        x = P + max([len(states[t][1]) for t in A] or [0])
        dl = [deploy(B) for B in V]
        y = max(v for v, _ in dl)
        z = deploy(A)
        assert x <= y <= z[0]
        key = root, y - x, z[0] - x
        hist[key] += m
        witness.setdefault(key, [s, list(map(len, V)), x, dl, z])
    return [[*k, c, witness[k]] for k, c in sorted(hist.items())]


def run():
    old = past(58, "calibrations_poles")
    R, T = registers()
    a, b, c = (R[j] >> 2 for j in (J, I, 0))
    return {
        k: census(T, code(~z), code(z), old[k]) for k, z in (("A", a > b), ("C", c > a))
    }


if __name__ == "__main__":
    emit(run)

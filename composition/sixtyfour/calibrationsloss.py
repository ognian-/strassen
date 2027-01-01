"""LXIV. Group clean trees by consumed state and lost register name."""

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

        counts = Counter()
        first = {}
        for j, L, R in trials(S):
            if not (v := subtree(R)) or not (u := subtree(L)):
                continue
            t = repair((x, y, L[2]))
            w = ((t, j),) if t >= 0 else ()
            for (a, b, f), m, l in u:
                for (A, B, F), M, r in v:
                    s = f"1{j:06b}" + l + r
                    key = (len(s), 0, 0, tuple(sorted(w + f + F)))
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
    changes = Counter()
    witnesses = {}
    ties = Counter()

    @cache
    def costs(p, block):
        def price(B):
            if not B:
                return p
            return min(p + sum(len(states[t][1]) for t in B), quote(p, B, False)[0])

        return (
            p + max([len(states[t][1]) for t in block] or [0]),
            max(
                price(tuple(t for t in block if len(states[t][0][2]) == d))
                for d in (1, 2, 3)
            ),
            price(block),
        )

    for (_, _, pairs), m, s in clean:
        p = (len(s) - 2) // 9
        F = tuple(t for t, j in pairs)
        d = tuple(len(states[x][0][2]) for x in F)
        root = next((j for (x, j), k in zip(pairs, d, strict=True) if k == 1), -1)
        options = {-1: costs(p, F)}
        for j in sorted({i for t, i in pairs}):
            options[j] = costs(p, tuple(t for t, i in pairs if i != j))
        order = tuple(options)
        others = tuple(
            min(r[h] for j, r in options.items() if root < 0 or j != root)
            for h in range(3)
        )
        diff = (
            tuple(a - b for a, b in zip(others, options[root], strict=True))
            if root != -1
            else ()
        )
        row = [
            s,
            p,
            [j for t, j in pairs],
            d,
            [len(states[t][1]) for t in F],
            root,
            order,
            list(options.values()),
            others,
        ]
        hist[diff] += m
        witnesses.setdefault(diff, row)
        typ = (
            ()
            if root < 0
            else tuple(
                (x > y) - (x < y) for x, y in ((diff[1], diff[0]), (diff[0], diff[2]))
            )
        )
        changes[typ] += m
        for tag in (0, 1):
            W = [j for j in order if not tag or j != root or root == -1]
            sets = [
                {j for j in W if options[j][k] == min(options[i][k] for i in W)}
                for k in range(3)
            ]
            key = (
                tag,
                *[bool(sets[i] & sets[(i + 1) % 3]) for i in range(3)],
                bool(set.intersection(*sets)),
            )
            ties[key] += m
            if not key[-1]:
                witnesses.setdefault(key, row)
    print("counts", changes, ties, flush=True)
    return {
        "front": [[k, v, witnesses[k]] for k, v in sorted(hist.items())],
        "common": [[k, v, witnesses.get(k)] for k, v in sorted(ties.items())],
        "change": [[k, v] for k, v in sorted(changes.items())],
    }


def run():
    old = past(58, "calibrations_poles")
    R, T = registers()
    a, b, c = (R[j] >> 2 for j in (J, I, 0))
    return {
        k: census(T, code(~z), code(z), old[k]) for k, z in (("A", a > b), ("C", c > a))
    }


if __name__ == "__main__":
    emit(run)

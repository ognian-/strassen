"""One global withdrawal from twelve active names in the ordered conventions."""

from collections import Counter
from functools import reduce
from itertools import combinations, product
from operator import or_
from pathlib import Path

import numpy as np

from ..fiftyfour._prioritysets import VARIANTS
from ..fiftyfour.common import past
from ..fiftyfour.priorityclauses import expand, minimal
from ._cornerread import alphabets

MODES = "first", "recent"
SUPPORT = ((17,), (18,), (19, 24), (20,), (26,))
QUOTA = (2, 2, 2, 4, 2)
MIDDLE = 2, 4, 5, 6, 7, 8


def union(S):
    return reduce(or_, S, 0)


def private(F):
    return tuple(x & ~union(F[:i] + F[i + 1 :]) for i, x in enumerate(F))


def letters(mode, data, masks):
    # Transpose the full projected incidence matrix in one packed operation.
    marks = data["marks"]
    alphabet = [
        i * len(marks) + j for i, j in product(range(data["orders"]), VARIANTS[mode])
    ]
    used = sum(1 << l for l in alphabet)
    sub = [p & used for p in masks]
    clauses = sorted(
        {x for f in data["functions"] for x in minimal({sub[j] for j in f})}
    )
    size = (used.bit_length() + 7) // 8
    raw = np.frombuffer(
        b"".join(x.to_bytes(size, "little") for x in clauses), np.uint8
    ).reshape(len(clauses), size)
    rows = np.packbits(
        np.unpackbits(raw, axis=1, bitorder="little").T, axis=1, bitorder="little"
    )
    E = {}
    lookup = {}
    for l in alphabet:
        x = int.from_bytes(rows[l], "little")
        i, j = divmod(l, len(marks))
        middle = next(p for p in marks[j] if p not in (1, 9))
        seed = 9 if 9 in marks[j] else 1
        E.setdefault(x, []).append((i, middle, seed))
        lookup[i, middle, seed] = x
    assert len(E) == 1188 and all(
        len({m for _, m, _ in options}) == 1 for options in E.values()
    )
    return E, lookup


def all_profiles(mode, E):
    old = past(54, "essentialslots")["modes"][mode]
    Z = list(E)
    families = set()
    seen = set()
    alternatives = []
    count = 0
    for line in Path(__file__).with_name("_privatepanels.txt").read_text().splitlines():
        rule, *refs = line.split()
        if rule != mode:
            continue
        F = tuple(Z[int(i)] for i in refs)
        P = private(F)
        U, Y = union(F), union(P)
        assert len(F) == 6 and all(P)
        key = U, tuple(sorted(P))
        assert key not in seen
        seen.add(key)
        # Reconstruct the census by prescribing the six private parts.
        groups = [[x for x in E if x & Y == p and not x & ~U] for p in P]
        for g in product(*groups):
            if union(g) == U and private(g) == P:
                families.add(tuple(sorted(g)))
        # Every mate of a transversal representative needs a shared private
        # clause. It must leave such a clause available in all five other groups.
        mates = [
            [x for x in E if x & p and all(r & ~x for r in P if r != p)] for p in P
        ]
        split = [
            (i, x)
            for i, (p, G) in enumerate(zip(P, mates, strict=True))
            for x in G
            if p & ~x
        ]
        if not split:
            continue
        assert len({i for i, x in split}) == 1
        count += 1
        options = sorted(
            tuple(sorted({o for x in G for o, _, _ in E[x]})) for G in mates
        )
        assert options == sorted(SUPPORT + (SUPPORT[3],))
        marks = [{m for x in g for _, m, _ in E[x]} for g in groups]
        assert all(g and g <= set(MIDDLE) for g in marks)
        for i, b in split:
            hit = P[i] & ~b
            new = [x for x in E if x & ~(U | b)]
            assert new and all(not hit & ~x for x in new)
            m = E[b][0][1]
            assert m in MIDDLE and not any(
                all(t & {m, j} for t in marks) for j in MIDDLE
            )
            alternatives.append(
                [len(seen) - 1, i, Z.index(b), hit.bit_count(), len(new)]
            )
    assert len(families) == old["search"][5][1] and len(seen) == old["tail"][-1]
    colors = Counter(len({E[x][0][1] for x in F}) for F in families)
    assert sorted(colors.items()) == [tuple(r) for r in old["colors"]]
    return [len(families), len(seen), count, sorted(colors.items()), alternatives]


def swaps(a, b):
    v = list(a)
    out = []
    for i, x in enumerate(b):
        k = v.index(x)
        while k > i:
            v[k], v[k - 1] = v[k - 1], v[k]
            out.append(k - 1)
            k -= 1
    assert tuple(v) == b and len(out) == sum(
        b.index(i) > b.index(j) for i, j in combinations(a, 2)
    )
    return out


def price():
    raw, sig, active, _ = alphabets()
    amounts = []
    for j in range(12):
        costs = [swaps(active[j % 9], p) for p in raw]
        amounts.append(
            [
                min((len(costs[i]), i) for i, h in enumerate(sig) if h in S)
                for S in SUPPORT
            ]
        )

    def reach(opt=None, budget=0):
        best = []
        b = {(0,) * 5: (0, ())}
        for j, L in enumerate(amounts):
            d = {}
            for q, (v, path) in b.items():
                for h, (cost, i) in enumerate(L):
                    if q[h] == QUOTA[h] or (
                        opt is not None and v + cost > opt[j] + budget
                    ):
                        continue
                    a = q[:h] + (q[h] + 1,) + q[h + 1 :]
                    r = (v + cost, path + ((h, i),))
                    if a not in d or r < d[a]:
                        d[a] = r
            if not d:
                return best, None
            best.append(min(d.values())[0])
            b = d
        return best, b[QUOTA]

    best, _ = reach()
    for bound in range(best[-1] + 1):
        _, record = reach(best, bound)
        if record and record[0] == best[-1]:
            break
    assert record and record[0] == best[-1]
    tags = [
        [(2, 1)] * 2,
        [(2, 1)] * 2,
        [(2, 1)] * 2,
        [(2, 9), (2, 9), (6, 1), (4, 1)],
        [(2, 1)] * 2,
    ]
    path = []
    total = 0
    for j, (g, i) in enumerate(record[1]):
        m, s = tags[g].pop(0)
        edits = swaps(active[j % 9], raw[i])
        total += len(edits)
        path.append([i, sig[i], m, s, edits, total])
    assert (
        total == best[-1]
        and max(x[-1] - v for x, v in zip(path, best, strict=True)) == bound
    )
    return {"minimum_prefix": best, "minimax_on_cheapest": bound, "path": path}


def hits(A, t):
    names = set()
    for k in range(1, t + 1):
        for S in combinations(range(len(A)), k):
            common = reduce(int.__and__, (A[i] for i in S))
            if common & ~union(x for i, x in enumerate(A) if i not in S):
                names.update(S)
    return sorted(names)


def verify(path, lookup):
    raw, sig, active, arrivals = alphabets()
    J = [(o, m, s) for _, o, m, s, _, _ in path]
    assert all((s, m) in arrivals for _, m, s in J)
    W = []
    j = next(i for i, (o, m, s) in enumerate(J) if o == 17)
    for duplicate in (0, 1):
        A = [lookup[o, 4 if duplicate and m == 6 else m, s] for o, m, s in J]
        assert all(hits(A[:i], 2) == list(range(i)) for i in range(1, len(A) + 1))
        old = hits(A, 1)
        removed = A[:j] + A[j + 1 :]
        names = [i + (i >= j) for i in hits(removed, 1)]
        assert len(names) == 2 - duplicate
        branches = []
        for o, m, s in [(6, 2, 9)] if duplicate else [(18, 4, 1), (6, 2, 9)]:
            assert (s, m) in arrivals
            z = lookup[o, m, s]
            after = hits(A[:j] + [z] + A[j + 1 :], 1)
            assert len(after) == 2 and (j in after) == (o == 6)
            x = path[j][0]
            options = [
                (len(swaps(active[j % 9], raw[i])), i)
                for i, h in enumerate(sig)
                if h == o
            ]
            k = min(options)[1]
            branches.append(
                [k, o, m, s, swaps(active[j % 9], raw[k]), swaps(raw[x], raw[k]), after]
            )
        W.append([duplicate, j, old, names, branches])
    return W


def run(times, inputs):
    data = past(54, "priorityclauses")
    masks = [expand(p, len(data["marks"])) for p in data["parts"]]
    result = price()
    for mode in MODES:
        E, lookup = letters(mode, data, masks)
        result[mode] = [all_profiles(mode, E), verify(result["path"], lookup)]
    return result

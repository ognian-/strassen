"""Literal held-graph discovery. Only training data enter address selection."""

from collections import Counter

import numpy as np

from ..fiftysix.sidebanks import decision_tree, deploy, fixed, group, maximal, physical
from ..fortyseven.common import past


def train(classes, i):
    # Leave-one-out partition computed by deleting the labeled coordinate.
    # Kept in original first-occurrence order even after duplicate collapse.
    G = {}
    for g, L in classes.items():
        key = tuple(
            sorted(
                a for v in g if (a := ((v & ((1 << i) - 1)) | ((v >> (1 + i)) << i)))
            )
        )
        G.setdefault(key, []).extend(L)
    return G


def fit(G, t):
    # Repeated-path lower bound on maximal partitions, then find a
    # distinct-path transversal using training data alone.
    pos = sum(1 << j for j, v in enumerate(t) if v)
    H = maximal(G)
    depth = next(
        d
        for d in range(3, 10)
        if decision_tree(H, pos, (1 << len(t)) - 1, d, False)[0] is not None
    )
    pool = {g: G[g] for g in H}
    required, cover = fixed(pool, t)
    key = {v: g for g, L in pool.items() for v in L[:3]}
    order = [key[L[0]] for L in required for _ in L]
    candidates = {g: [] for g in order}
    for g, V in candidates.items():
        seen = set()
        for v in sorted(G[g]):
            if v // 8 not in seen:
                V.append(v)
                seen.add(v // 8)
                if len(seen) == len(order):
                    break

    def distinct(ids, used):
        if len(ids) == len(order):
            return ids
        for g, alternatives in candidates.items():
            if len({v // 8 for v in alternatives} - used) < order[len(ids) :].count(g):
                return None
        for j in candidates[order[len(ids)]]:
            if j // 8 not in used:
                Z = distinct(ids + [j], used | {j // 8})
                if Z is not None:
                    return Z
        return None

    ids = distinct([], set())
    lower = sum(v for _, v in cover)
    if ids is None:
        # Keep as many literal alternatives as possible. Supplement the
        # uncovered obligations with new-path purchases, most pairs first.
        ids = []
        for g in sorted(order, key=lambda h: len(candidates[h])):
            q = next(
                (v for v in candidates[g] if v // 8 not in {j // 8 for j in ids}), None
            )
            if q is not None:
                ids.append(q)
        pairs = [(i, j) for i, u in enumerate(t) for j, v in enumerate(t) if u < v]

        def split(g):
            return {
                (i, j) for i, j in pairs if not any((a >> i) & (a >> j) & 1 for a in g)
            }

        supply = {j: g for g, S in G.items() for j in S}
        served = Counter(p for j in ids for p in split(supply[j]))
        while any(served[p] < 3 for p in pairs):
            need = {p for p in pairs if served[p] < 3}
            used = {v // 8 for v in ids}
            choice = min(
                (-len(split(g) & need), j)
                for g, L in G.items()
                if (j := next((q for q in sorted(L) if q // 8 not in used), None))
                is not None
            )
            assert choice[0] < 0
            ids.append(choice[1])
            served.update(split(supply[choice[1]]))
    return ids, depth, lower


def held(A, t, row, goal, P):
    code = {tuple(x[:3]): x[-1] for x in P}
    G = [dict(zip(map(int, col), [0] * len(col), strict=True)) for col in A.T]
    for j, col in enumerate(A.T):
        for i, k in enumerate(col):
            G[j][int(k)] |= 1 << i
    records = Counter()

    def visit(C, S, U, bad):
        j = code.get((C, S, U))
        if j is None:
            v = {x for k, x in enumerate(t) if (C | S) >> k & 1}
            assert len(v) <= 1
            status = "accept" if goal in v else "wrong" if v else "refuse"
            records[int(bad), status, U.bit_count()] += 1
            return
        assert not U >> j & 1
        z = int(row[j])
        for a in [z] if bad else sorted(set(G[j]) | {z, -1}):
            m = G[j].get(a, 0)
            visit(C & m, (S & m) | (C & ~m), U | 1 << j, bad or a != z)

    visit((1 << len(t)) - 1, 0, 0, False)
    return [[*k, v] for k, v in sorted(records.items())]


def survey(B, slots, t):
    classes = {}
    for j in slots:
        classes.setdefault(group(B[:, j]), []).append(int(j))
    out = []
    for i in (0, 3):
        target = t[:i] + t[i + 1 :]
        G = train(classes, i)
        ids, d, lower = fit(G, target)
        A = np.delete(B[:, ids], i, axis=0)
        assert len({j // 8 for j in ids}) == len(ids)
        first = d
        pos = sum(1 << j for j, v in enumerate(target) if v)
        partitions = [group(q) for q in A.T]
        while decision_tree(partitions, pos, (1 << 27) - 1, d, True)[0] is None:
            d += 1
            assert d <= len(ids)
        P, _ = deploy(A, target, d)
        records = held(A, target, B[i, ids], t[i], P)
        w = len(ids)
        bits = 17 * w + 27 * (24 * w + 2) + len(P) * (54 + w + 4)
        prices = [
            len(slots) * 27,
            (bits + 23) // 24,
            27 * w,
            (28 + len(P).bit_length()) * d,
        ]
        out.append([i, ids, d, len(P), records, prices, [lower, first]])
    return out


def evaluate(A=None):
    if A is None:
        A = physical()
    orders = past(56, "sidebanks")["orders"]
    bills = past(56, "sidebill")["orders"]
    out = []
    for (lane, rev, need, *_, t, side, inputs), bill in zip(orders, bills, strict=True):
        assert bill[:3] == [lane, rev, need]
        assert all(
            (m > 0) == (a > 0) == bool(hit)
            for rows, _ in bill[-1]
            for (m, a), hit in zip(rows, t, strict=True)
        )
        B = A[:, (np.arange(A.shape[1]) % 5 != 0) == lane]
        if rev:
            B = B[:, ::-1]
        n = B.shape[1]
        B = B.reshape(28, -1)
        assert need == max(
            int((B[i] != B[j]).argmax()) + 1
            for i, b in enumerate(t)
            for j, d in enumerate(t)
            if b < d
        )
        slots = np.arange(n * 4, n * 8)
        r = n - 1 - slots // 8 if rev else slots // 8
        data = [survey(B, s, t) for s in (slots[r % 5 == 3], slots)]
        out.append([lane, rev, need, data])
    return out

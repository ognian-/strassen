"""Measuring actual recursive products on transported graded volume words."""

from collections import Counter, defaultdict
from functools import lru_cache, reduce
from itertools import combinations_with_replacement, permutations, product
from operator import matmul

import numpy as np

from ..fiftyeight.exterior import installed
from ..fortyseven.common import past
from ..sixty.choicesbase import emit
from .spinorplanes import E, L, T


def bank(name):
    if name == "recursive":

        def array(L):
            return np.array(
                [[L.get((i + 1, j + 1), 0) for j in range(2)] for i in range(2)]
            )

        terms = [tuple(map(array, w)) for w in installed()]
        four = [
            tuple(np.kron(a, b) for a, b in zip(u, v, strict=True))
            for u, v in product(terms, repeat=2)
        ]
    else:
        units = np.eye(16, dtype=int).reshape(4, 4, 4, 4)
        four = [
            (units[i, j], units[j, k], units[i, k])
            for i, j, k in product(range(4), repeat=3)
        ]
    A, B, C = np.asarray(four).transpose(1, 0, 2, 3)
    target = np.zeros((4,) * 6, dtype=int)
    for i, j, k in product(range(4), repeat=3):
        target[i, j, j, k, i, k] = 1
    assert np.array_equal(np.einsum("aij,akl,amn->ijklmn", A, B, C), target)
    # The outer 2x2 split is classical. Retain all off-diagonal terms.
    K = np.eye(4, dtype=int).reshape(2, 2, 2, 2)
    full = np.asarray(
        [
            [np.kron(K[i, j], A), np.kron(K[j, k], B), np.kron(K[i, k], C)]
            for i, j, k in product(range(2), repeat=3)
        ]
    )
    return full.transpose(1, 0, 2, 3, 4).reshape(3, -1, 8, 8)


def words():
    X = np.block([[np.zeros_like(E), E], [E, np.zeros_like(E)]])
    G = [X, *[np.block([[np.zeros_like(E), z], [-z, np.zeros_like(E)]]) for z in L[1:]]]
    U, V = [
        reduce(matmul, [G[i] for i in part]) for part in [(0, 1, 2, 4), (3, 5, 6, 7)]
    ]
    assert np.array_equal(
        U @ V, np.block([[E, np.zeros_like(E)], [np.zeros_like(E), -E]])
    )
    assert np.array_equal(U[:8, :8], -U[8:, 8:])
    assert np.array_equal(V[:8, :8], V[8:, 8:])
    X = U[:8, :8]
    assert np.array_equal(X, X.T) and np.array_equal(V[:8, :8], X.T)
    signed = np.nonzero(X == 1)[0].tolist()
    assert signed == [2, 5]
    return X


def histories():
    X = words()
    signs = (T.sum(axis=2) < 0).astype(int)
    tables = [t[0] for t in past(60, "observations_controller")["types"]]
    assert tables[0] == 32768
    records = []
    matrices = {}
    for a, b, c in permutations(range(1, 8), 3):
        if a ^ b == c:
            continue
        row = [0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c]
        P = E[row]
        u = row.index(7)
        pair = tuple(sorted([row.index(2), row.index(5)]))
        assert pair[0] ^ pair[1] == u
        value = P @ X @ P.T
        assert np.array_equal(value, matrices.setdefault(pair, value))
        assert set(np.nonzero(value == 1)[0]) == set(pair)
        assert np.array_equal(np.abs(value), E[[z ^ u for z in range(8)]])
        receipt = sum(
            int(x) << i for i, x in enumerate(signs[np.ix_(row, row)].flatten())
        )

        def quad(x):
            return int(x & 6 == 6) + 2 * int(x & 5 == 5) + 4 * int(x & 3 == 3)

        correction = []
        for z in range(8):
            q = quad(row[z])
            y = sum(((row[1 << i] & q).bit_count() % 2) << i for i in range(3))
            correction.append(y ^ quad(z))
            assert ((tables[0] >> (row[z] + 8)) & 1) == int(z == u)
        act = tuple(
            sum(
                ((t >> (x + 8 * h)) & 1) << (z + 8 * h)
                for z, x in enumerate(row)
                for h in range(2)
            )
            for t in tables
        )
        records.append((row, pair, u, receipt, tuple(correction), act))
    labels = sorted(matrices)
    cases = [(r, labels.index(p), u, t, k, o) for r, p, u, t, k, o in records]
    return labels, np.asarray([matrices[p] for p in labels]), cases


def evaluate(labels, matrices, frames, name):
    U, V, W = bank(name)
    w = len(U) // 8
    flat = lambda m: m.reshape(len(m), 64)
    A = flat(U)
    B = flat(V)
    C = flat(W)
    values = (flat(matrices) @ A.T) * (flat(matrices.transpose(0, 2, 1)) @ B.T)
    assert np.array_equal(values @ C, np.tile(E.reshape(1, 64), (21, 1)))
    # Transport both inputs contravariantly and the output covariantly.
    original = words()
    for r, p, *_ in frames:
        back = np.argsort(r)
        P = E[r]
        tx = P @ original @ P.T
        assert np.array_equal(tx, matrices[p])
        # Multilinear coefficients in the old basis, on every leg.
        perm = (8 * back[:, None] + back[None, :]).ravel()
        raw = (A[:, perm] @ original.ravel()) * (B[:, perm] @ original.T.ravel())
        assert np.array_equal(raw, values[p])
        assert np.array_equal(raw @ C[:, perm], E.ravel())
    # Termwise high-bit guard.
    for i, p in enumerate(labels):
        for j in np.flatnonzero(values[i]):
            h = j // w
            assert h // 4 == h % 2 and (h // 4) ^ (h // 2 % 2) == (p[0] ^ p[1]) // 4
    return values


def partitions(frames):
    masks = {}
    for key in ["polar", "signs", "u", "correction", "controller", "signs-u", "frame"]:
        groups = defaultdict(set)
        for i, (_, p, u, s, e, f) in enumerate(frames):
            item = {
                "polar": 0,
                "signs": s,
                "u": u,
                "correction": e,
                "controller": f,
                "signs-u": (s, u),
                "frame": i,
            }[key]
            groups[item].add(p)
        masks[key] = sorted(tuple(sorted(v)) for v in groups.values())
    return masks


def observables(labels, frames, values):
    def classes(S, with_table=False):
        groups = defaultdict(list)
        for r, p, u, s, k, f in frames:
            groups[tuple(S[p]), s if with_table else 0].append((p, u, k, f))
        return sorted(
            Counter(
                (len(g), *[len({v[i] for v in g}) for i in range(4)])
                for g in groups.values()
            ).items()
        )

    return [classes(values), classes(values, True)]


def obligations(labels, groups, target):
    # The sign of a probe flips when the missing orientation flips.
    pairs = set()
    for cell in groups:
        for i, j in combinations_with_replacement(cell, 2):
            ui, uj = [labels[k][0] ^ labels[k][1] for k in (i, j)]
            pairs.add((i, j, -1))
            if i != j and (target == "pair" or (target == "shift" and ui != uj)):
                pairs.add((i, j, 1))
    return tuple(sorted(pairs))


def first(seq, eligible):
    order = {int(t): i for i, t in enumerate(seq)}
    if not eligible:
        return 0
    return max(1 + min(order[z] for z in row) for row in eligible)


def readers(labels, values):
    m = values.shape[1]
    cols = values.T
    support = [(labels[z][0] ^ labels[z][1]) // 4 for z in range(21)]
    cond = {}
    for i, j in combinations_with_replacement(range(21), 2):
        for s in (-1, 1):
            cond[i, j, s] = tuple(
                map(int, np.flatnonzero(cols[:, i] != s * cols[:, j]))
            )

    @lru_cache(None)
    def cover(pairs, loss):
        if not pairs:
            return ()
        constraints = [cond[t] for t in pairs]
        if min(map(len, constraints)) <= loss:
            return None
        # Coalesce indistinguishable actions, retaining two real addresses
        # if one selected entry can disappear.
        same = defaultdict(list)
        union = set().union(*constraints)
        for j in sorted(union):
            mask = sum(1 << i for i, row in enumerate(constraints) if j in row)
            if mask:
                same[mask].append(j)
        actions = list(same)
        # Exact set-cover recurrence on residual multiplicities. At loss one
        # use every physical probe at most once.
        choices = [(x, j) for x in actions for j in same[x][: loss + 1]]
        options = [
            sum(1 << k for k, (x, j) in enumerate(choices) if x >> i & 1)
            for i in range(len(constraints))
        ]

        def members(x):
            while x:
                n = x & -x
                yield n.bit_length() - 1
                x -= n

        best = [None]
        seen = {}

        def solve(todo, twice, allowed, path):
            if not todo:
                if best[0] is None or len(path) < len(best[0]):
                    best[0] = path
                return
            if best[0] is not None and len(path) + 1 + bool(twice) >= len(best[0]):
                return
            key = (todo, twice, allowed)
            if len(path) >= seen.get(key, m + 1):
                return
            seen[key] = len(path)
            b = min(
                members(todo),
                key=lambda i: (options[i] & allowed).bit_count() - ((twice >> i) & 1),
            )
            hits = options[b] & allowed
            if hits.bit_count() <= ((twice >> b) & 1):
                return
            for k in sorted(
                members(hits), key=lambda k: (-(choices[k][0] & todo).bit_count(), k)
            ):
                x, j = choices[k]
                allowed ^= 1 << k
                solve((todo & ~x) | twice, twice & ~x, allowed, path + (j,))

        need = (1 << len(constraints)) - 1
        solve(need, need if loss else 0, (1 << len(choices)) - 1, ())
        assert best[0] is not None
        return best[0]

    @lru_cache(None)
    def receipt(groups, target, loss=0):
        duty = obligations(labels, groups, target)
        blocks = []
        for v in (0, 1):
            got = cover(
                tuple(t for t in duty if support[t[0]] == support[t[1]] == v), loss
            )
            if got is None:
                return None
            blocks.extend(got)
        ans = tuple(sorted(blocks))
        assert all(sum(j in cond[t] for j in ans) > loss for t in duty)
        return ans

    def panel(groups, target, loss):
        R = tuple(sorted(set(groups)))
        late = receipt(R, target, loss)
        if late is None:
            return None
        by = {x: receipt((x,), target, loss) for x in R}
        return [
            late,
            sorted(Counter(len(by[x]) for x in groups).items()),
            sorted(by.items()),
        ]

    def schedule(groups, target):
        pairs = obligations(labels, groups, target)
        checks = [cond[t] for t in pairs]
        if not all(checks):
            return None
        a = list(range(m))
        b = [z for t in range(m // 8) for z in range(t, m, m // 8)]
        return [first(seq, checks) for seq in (a, b, a[::-1], b[::-1])]

    return panel, schedule


def bank_test(labels, frames, values):
    groups = partitions(frames)
    inspect, schedule = readers(labels, values)
    table = []
    for category, items in groups.items():
        for target in ["sign", "shift", "pair"]:
            forward = inspect(items, target, 0)
            delayed = schedule(items, target)
            table.append([category, target, forward, delayed])
    loss = [
        (target, inspect(groups[target], "sign", 1))
        for target in ["polar", "u", "frame"]
    ]
    return {
        "classes": observables(labels, frames, values),
        "prices": table,
        "loss": loss,
        "tapes": [[[int(i), int(v[i])] for i in np.flatnonzero(v)] for v in values],
        "count": values.shape[1],
    }


def run():
    labels, matrices, frames = histories()
    return {
        "labels": labels,
        "frames": frames,
        "banks": {
            name: bank_test(labels, frames, evaluate(labels, matrices, frames, name))
            for name in ("classical", "recursive")
        },
    }


if __name__ == "__main__":
    emit(run)

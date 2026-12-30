"""A public two-rank predicate, a later flag, and exact rank-equality tests."""

import json
from functools import cache
from itertools import product

import numpy as np

from ..fiftyseven import horizons_rank as old
from ..fiftyseven.horizons_geometry import BASE


def threshold():
    data = old.past(56, "rankflag")["masses"]
    assert len(data) == 3012
    X = np.array([x for x, v in data])
    Y = np.array([v for x, v in data], dtype=np.int64)
    Mask = (X > 0) @ (1 << np.arange(7))
    paid = 10289
    scale = 187489

    @cache
    def mass(T):
        code = np.zeros(len(Y), dtype=np.int64)
        for t in T:
            code = code * 4 + np.maximum(0, X[:, t - 1] - 1)
        V = np.zeros((128, 4 ** len(T)), dtype=np.int64)
        np.add.at(V, (Mask, code), Y)
        for i in range(7):
            H = V.reshape((-1, 2, 1 << i, V.shape[1]))
            H[:, 0] += H[:, 1]
        return V

    @cache
    def price(s, T, allow):
        # Grant full disclosure conditional upon this paid question.
        v = mass(T)[s]
        good = mass(T)[127]
        if s == 127:
            return np.zeros(v.shape, dtype=np.int64)
        W = (
            np.minimum.reduce(
                [price(s | 1 << j, T, allow) for j in range(7) if not s >> j & 1]
            )
            + scale * v
        )
        if allow:
            for j in range(1, 8):
                if s >> (j - 1) & 1 and j not in T:
                    P = price(s, (*T, j), False).reshape((-1, 4)).sum(1)
                    W = np.minimum(W, P + paid * v)
        return np.where((v == good) | (good == 0), 0, W)

    @cache
    def pre(s):
        if not s:
            return 0
        return min(
            pre(s ^ 1 << i) + int(mass(())[s ^ 1 << i, 0])
            for i in range(7)
            if s >> i & 1
        )

    base = int(price(0, (), False)[0]) // scale
    assert base == 71823655907
    out = []
    for S, T, _ in old.orbits():
        s = sum(1 << (j - 1) for j in S)
        c = int(mass(())[s, 0])
        score = (pre(s) - base) * scale + paid * c + int(price(s, T, True).sum())
        out.append([list(S), list(T), score])
    # Optimize both binary decisions when exactly five passes precede the joint bit.
    plans = []
    for S, T, _ in old.orbits():
        if len(S) != 5 or len(T) != 2:
            continue
        s = sum(1 << (j - 1) for j in S)
        v = mass(T)[s]
        good = mass(T)[127]
        # After these five, either remaining pass suffices.
        assert all(
            np.array_equal(mass(T)[s | 1 << i], good)
            for i in range(7)
            if not s >> i & 1
        )
        big = 10**14

        def costs(v, g, big=big):
            return [np.where(g > 0, big, 0), np.where(v > g, big, 0), v * scale]

        menu = costs(v, good)
        keys = list(range(3))
        for j in S:
            A = mass((*T, j))
            a = A[s].reshape((-1, 4))
            g = A[127].reshape((-1, 4))
            for z in range(1, 8):
                q = np.array([z >> k & 1 for k in range(4)], dtype=np.int64)
                L = [costs(a @ p, g @ p) for p in (q, 1 - q)]
                for b, c in product(range(3), repeat=2):
                    menu.append(np.minimum(big, L[0][b] + L[1][c] + v * paid))
                    keys.append((j, z, b, c))
        V = np.stack(menu)
        best, pair, yes = old.best_bit(V, big)
        plans.append(
            [
                S,
                T,
                best + (pre(s) - base) * scale + paid * int(v.sum()),
                [keys[i] for i in pair],
                yes,
            ]
        )
    return {"relaxed": out, "five": plans}


def span(bits, target):
    B = {}
    for v in bits:
        while v and v.bit_length() in B:
            v ^= B[v.bit_length()]
        if v:
            B[v.bit_length()] = v
    while target and target.bit_length() in B:
        target ^= B[target.bit_length()]
    return len(B), target


def pivots():
    from ..fiftysix import hubprice as hb

    tr = hb.tradeoff
    Z = json.loads((BASE / "horizons.json").read_text())["crosses"]
    result = {}
    W = np.array(Z["weights"])
    charges = np.array(Z["charges"])
    a, b = charges[:, :15].max(1), charges[:, 15]
    delta = 2 * b - 6 * a
    cap = (a - delta) * 4 + (7 * delta - 6 * a) // 2
    prices, _ = hb.tariffs()
    for t in (0, 1, 3):
        slots = []
        rows = []
        for rev, g in tr.orientations():
            e = tr.change(t, g)
            for L, P, Q in hb.TESTS:
                G = tr.matrix(L, [tr.ARCS[e]], True)
                I = np.eye(4, dtype=int)
                rows.append(tr.cost(G, np.kron(I, P), np.kron(I, Q)))
                slots.append((rev, g, L, P, Q, G))
        residual = W @ rows - 2 * b + delta - cap
        assert residual.max() == 0
        tight = np.flatnonzero(residual == 0)
        use = np.flatnonzero(W[tight].sum(0))
        labels = np.flatnonzero((charges[tight, :15] == a[tight, None]).all(0)) + 1
        # Every tight observation must exhaust exactly the same label counts.
        # The exterior has p+1 intact blocks and p centers, 4p+10 remaining products.
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form

        allowed = np.flatnonzero(
            (charges[tight, 16:] == (4 * a[tight] - b[tight])[:, None]).all(0)
        )
        demand = [10]
        system = [[1] * len(labels) + [-4] * len(allowed)]
        for u in use:
            bill = prices[u]
            demand.append(int(rows[u] + bill[15]))
            system.append(
                [int(bill[s - 1]) for s in labels]
                + [-int(bill[15] + bill[16 + c]) for c in allowed]
            )
        H = Matrix(system)
        J = H.row_join(Matrix(demand))
        ledger = [
            allowed.tolist(),
            H.rank(),
            J.rank(),
            hermite_normal_form(H) == hermite_normal_form(J),
        ]
        sides = [np.ones((len(labels), 16), dtype=bool) for _ in range(2)]
        for idx in use:
            rev, g, L, P, Q, G = slots[idx]
            I = np.eye(4, dtype=int)
            K = tr.kernel((np.kron(I, P) @ G).T)
            J = tr.kernel(G @ np.kron(I, Q))
            if not len(K) and not len(J):
                continue
            S = (labels[:, None] >> np.arange(4)) % 2
            coef = np.einsum("it,tjk->ijk", S, L[list(g)])
            for j, (A, N) in enumerate(
                [(K, P @ coef), (J, (coef @ Q).transpose((0, 2, 1)))]
            ):
                if not len(A):
                    continue
                h = g[0] >> (1 - j) & 1
                vec = np.arange(4) ^ (h + 2 * rev)
                vals = (np.arange(16)[:, None] >> vec) % 2
                test = np.einsum(
                    "bkw,vk,swz->svbz",
                    A.reshape((len(A), 4, -1)),
                    vals,
                    N,
                    optimize=True,
                )
                sides[j ^ rev] &= ~(test % 2).any(axis=(2, 3))
        target = [1 << (4 * i + j) for i, j in product(range(2), repeat=2)]
        target = [v | (v << 10) for v in target]
        i, j, l = tr.ARCS[t]
        target[l] ^= 1 << (4 * (2 + i) + j)
        bits = sum(b << (16 * i) for i, b in enumerate(target))
        rows = []
        for idx, label in enumerate(labels.tolist()):
            for x in range(1, 16):
                if not sides[0][idx, x]:
                    continue
                for y in range(1, 16):
                    if sides[1][idx, y]:
                        v = sum(y << (4 * i) for i in range(4) if x >> i & 1)
                        rows.append(
                            (
                                label,
                                sum(v << (16 * j) for j in range(4) if label >> j & 1),
                            )
                        )
        rank, bad = span([v for _, v in rows], bits)
        forced = (
            []
            if bad
            else [
                j for j in range(1, 16) if span([v for i, v in rows if i != j], bits)[1]
            ]
        )
        result[str(t)] = {
            "tight": tight.tolist(),
            "probes": use.tolist(),
            "labels": labels.tolist(),
            "size": len(rows),
            "rank": rank,
            "bad": bad,
            "forced": forced,
            "ledger": ledger,
        }
    return result


def jordan():
    from sympy import Matrix, eye, zeros

    out = []
    for P in [
        Matrix([[1, 1], [0, 1]]),
        Matrix([[2, 1], [-1, 0]]),
        Matrix([[2, 1], [1, 1]]),
    ]:
        Q = P.inv()
        h = len(P.col(0))
        I = eye(h)
        # Common short labels a+d, a and d have the same block rank.
        A = I.row_join(Q).col_join(P.row_join(I))
        assert A.rank() == h
        for indices in [(0,), (1,), (0, 1)]:
            k = len(indices)
            B = A.extract(
                [*indices, *[i + h for i in indices]],
                [*indices, *[i + h for i in indices]],
            )
            R = P.extract(indices, indices)
            S = Q.extract(indices, indices)
            extra = (eye(k) - R * S).rank()
            assert B.rank() == k + extra
            # A defective rational Jordan block or irreducible rational quadratic
            # costs k+1 via a one-column update to distinct rational eigenvalues.
            prices = []
            for U in (R, S):
                if k == 1:
                    prices.append(k)
                    continue
                assert (
                    not all(x.is_rational for x in U.eigenvals())
                    or not U.is_diagonalizable()
                )
                for i, j, s in product(range(k), range(k), range(-8, 9)):
                    T = zeros(k)
                    T[i, j] = s
                    if (
                        s
                        and len((U - T).eigenvals()) == 2
                        and all(x.is_rational for x in (U - T).eigenvals())
                    ):
                        break
                else:
                    raise AssertionError
                prices.append(k + 1)
            bill = 3 * B.rank() + 2 * sum(prices)
            out.append([P.tolist(), indices, extra, bill])
    return json.loads(json.dumps(out, default=int))

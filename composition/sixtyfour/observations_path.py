"""One projection, all lifts. No direction besides the nominated one need be absent."""

from itertools import product

from ..sixtythree.observations_boards import M, boards


def reps():
    S = set(boards())
    while S:
        A = min(S)
        T = set()
        for a, b, c in product(range(1, 8), repeat=3):
            Y = (a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
            if 0 in Y:
                continue
            for z in A:
                T.add(
                    tuple(
                        sorted(
                            sum(
                                (((x ^ z) >> j) & 1) << (y - 1) for j, y in enumerate(Y)
                            )
                            for x in A
                        )
                    )
                )
        assert T <= S
        D = {x: [i for i, V in M[x].items() if set(V) <= set(A)] for x in A}
        yield D, len(T)
        S -= T


def trial(D, Y=127, anchor=None, limit=64):
    from pysat.card import CardEnc
    from pysat.solvers import Cadical195

    words = sorted({w & Y for w in range(128) if not w.bit_count() % 2})
    ids = {(x, z): t for t, (x, z) in enumerate(product(D, words), 1)}
    T = []
    n = len(ids)
    O = {}
    for x, S in D.items():
        T.append([ids[x, z] for z in words])
        for z in words:
            labels = []
            for r, t in product(S, (0, 1)):
                n += 1
                L = []
                for y in M[x][r]:
                    j, k = [i for i in range(7) if (x ^ y) >> i & 1 and i != r - 1]
                    a, b = 1 << j, 1 << k
                    for v in (
                        [(1 << (r - 1)) ^ a, (1 << (r - 1)) ^ b] if t else [0, a ^ b]
                    ):
                        L.append(ids[y, z ^ (v & Y)])
                labels.append(n)
                T.extend([-n, i] for i in L)
                O[x, z, r, t] = n
            T.append([-ids[x, z], *labels])
    if not anchor:
        anchor = next(x for x, S in D.items() if len(S) == 1)
    T.extend([[ids[anchor, 0]], [O[anchor, 0, D[anchor][0], 0]]])
    C = CardEnc.atmost(list(ids.values()), limit, n, encoding=6)
    with Cadical195(bootstrap_with=T + C.clauses) as g:
        g.conf_budget(400)
        a = g.solve_limited()
        K = set(g.get_model()) if a else set()
        return [
            a,
            g.accum_stats()["conflicts"],
            [[x, j] for (x, j), v in ids.items() if v in K],
        ]


def span(L):
    X = {0}
    for t in L:
        X.update({x ^ t for x in X})
    return X


def controls():
    from ..sixtythree.observations_boards import H, triples

    U = set(H())
    A = span(triples(1))
    B = set()
    for x in span([1 << j for j in range(1, 15, 2)]):
        t = 1
        for j in range(1, 15, 2):
            if x >> j & 1:
                t ^= j + 1
        B.add((x ^ (1 << (t - 1))) ^ 1)
    results = []
    for S in (A, B):
        assert len(S) == 128 and S <= U
        new = set()
        for x in S:
            (v,) = [i for i in range(1, 16) if all(x ^ y in S for y in triples(i))]
            new.add(x ^ (1 << (v - 1)))
        seen = {y ^ e for y in new for e in [0, *[1 << i for i in range(15)]]}
        assert len(new) == 128
        T = S | new
        # Coefficients of the actual reduced binary polynomial via Mobius inversion.
        coeff = [int(i in T) for i in range(1 << 15)]
        for j in range(15):
            for i in range(1 << 15):
                if i >> j & 1:
                    coeff[i] ^= coeff[i ^ (1 << j)]
        results.append(
            [
                len(seen),
                max(i.bit_count() for i, c in enumerate(coeff) if c),
                [len(T ^ {x ^ (1 << j) for x in T}) for j in range(15)],
            ]
        )
    L = [span(triples(i)) for i in range(1, 16)]
    tests = []
    for i, X in enumerate(L):
        for Y in L[:i]:
            U = X & Y
            tests.append([len(U), len({x ^ y for x, y in product(X, Y)})])
    assert tests == [[16, 1024]] * 105
    return results, tests


def run():
    return {"weak": [[n, D, trial(D)[:2]] for D, n in reps()], "strong": controls()}


if __name__ == "__main__":
    from ._write import emit

    emit(run)

"""A fixed height-four gallery schedule with a silent failed step."""

from itertools import combinations, product

from ..sixty.renewgalleries import (
    demand,
    gallery,
    mul,
    norm,
    positive,
    probe,
    reduce,
    roots,
    sub,
)
from ..sixty.renewmotion import BANK
from .calibrations import save


def path(steps, loss):
    # The loss is the one-based index of an omitted generator, or zero.
    a = 0
    yield a
    for j, d in enumerate(steps, 1):
        if j < loss or loss == 0:
            a += d
        elif j > loss:
            a -= d
        yield a


def critical(n, pause=False):
    L = 1 << (n - 1)
    all_marks = (1 << L) - 1
    m = [{1: all_marks, -1: 0}]
    for j in range(n - 1):
        block = 1 << j
        half = all_marks // ((1 << block) + 1)
        m.append({1: half, -1: half << block})
    good = []
    for steps in product((-1, 0, 1) if pause else (-1, 1), repeat=n - 1):
        if steps > tuple(-u for u in steps):
            continue
        candidates = all_marks
        for loss in range(n):
            if loss and not steps[loss - 1]:
                continue
            for sign in (-1, 1):
                C = [0] * 5
                for j, a in enumerate(path(steps, loss)):
                    C[(sign * a + 1) % 5] |= m[j][1]
                    C[(sign * a - 1) % 5] |= m[j][-1]
                candidates &= C[0] & C[1] & C[2] & C[3] & C[4]
                if not candidates:
                    break
            if not candidates:
                break
        if candidates:
            good.append(
                (
                    steps,
                    [
                        (1, *(1 - 2 * (i >> j & 1) for j in range(n - 1)))
                        for i in range(L)
                        if candidates >> i & 1
                    ],
                )
            )
    return good


def design(m, t):
    n = 2 * m
    H = gallery(m)
    worlds = list(product(range(n), (-1, 1)))
    outputs = [
        [demand(m, H[(i + (-1) ** i * a) % n], s * t) for i, s in worlds]
        for a in range(n)
    ]
    reps = [j for j, D in enumerate(outputs[0]) if outputs[0].index(D) == j]
    cols = [[probe(D, *BANK[q]) for D in outputs[0]] for q in (1, 2, 0, 3)]

    def ix(j, d):
        i, s = worlds[j]
        return 2 * ((i + (-1) ** i * d) % n) + int(s > 0)

    assert all(
        outputs[d][j] == outputs[0][ix(j, d)]
        for d in range(n)
        for j in range(len(worlds))
    )
    if m == 6:
        assert reps == list(range(n))
        assert all(outputs[d][:n] == outputs[d][n:] for d in range(n))
    return worlds, reps, cols, ix


def cell(m, t, prime):
    worlds, reps, cols, ix = design(m, t)
    root = min(roots(m, prime)) if prime else None

    def sep(i, j, q):
        d = sub(cols[q][i], cols[q][j])
        return (
            bool(reduce(d, root, prime))
            if prime
            else positive(
                m,
                sub(
                    mul(m, d, d),
                    (
                        400
                        * norm(BANK[(1, 2, 0, 3)[q]][0])
                        * norm(BANK[(1, 2, 0, 3)[q]][1]),
                        0,
                    ),
                ),
            )
        )

    N = range(len(worlds))
    apart = [[[sep(i, j, q) for j in N] for i in N] for q in range(4)]

    def test(steps, marks, known=False, alternating=False):
        # A known step sequence always succeeds in the reference experiment.
        paths = [
            list(path(steps, loss))
            for loss in range(len(marks))
            if not loss or steps[loss - 1] and not known
        ]
        H = [
            [
                [ix(j, d) ^ int(alternating and k % 2) for j in N]
                for k, d in enumerate(v)
            ]
            for v in paths
        ]
        A = [apart[{1: 0, -1: 1, 0: 2, 2: 3}[q]] for q in marks]
        same = opp = 0
        first = None
        for i, j in combinations(reps, 2):
            ambiguity = next(
                (
                    (r, s)
                    for r, R in enumerate(H)
                    for s, S in enumerate(H)
                    if not any(a[u[i]][v[j]] for a, u, v in zip(A, R, S, strict=True))
                ),
                None,
            )
            if ambiguity is not None:
                if i % 2 == j % 2:
                    same += 1
                else:
                    opp += 1
                if first is None:
                    first = [worlds[i], worlds[j], *ambiguity]
        return [same, opp, first]

    return test


def run():
    critical_sets = {n: critical(n, True) for n in range(5, 9)}
    assert all(not critical_sets[n] for n in (5, 6, 7))
    assert len(critical_sets[8]) == 4
    assert all(0 not in steps and len(marks) == 1 for steps, marks in critical_sets[8])
    tests = []
    signproof = []
    marks = (1, -1) * 4
    for m, t, p in product((5, 6), (11, 31), (0, 59, 61)):
        test = cell(m, t, p)
        reference = test((-1,) * 4, (1,) * 5, known=True)
        damaged = test((-1,) * 4, (1,) * 5)
        short = test((-1,) * 7, marks)
        restore = test((-1,) * 8, (0, *marks))
        assert not reference[2] and not short[1] and not restore[2]
        tests.append([m, t, p, reference, damaged, short, restore])
        if not p:
            fixed = {(5, 11): marks, (6, 31): (2,)}.get((m, t), (0, 0, 0))
            visit = (-1,) * (len(fixed) - 1)
            bill = [test(visit, fixed, alternating=b) for b in (False, True)]
            assert all(not x[1] for x in bill)
            signproof.append([m, t, fixed, bill])
    aliases = []
    for t, p in ((11, 61), (31, 59)):
        worlds, _reps, cols, ix = design(6, t)
        H = gallery(6)
        root = min(roots(6, p))
        for step, k in product((-1, 1), (0, 1)):
            i = 2 * (1 if step == -1 else 4) + k
            j = ix(i, step)
            assert j == i + 2
            assert not reduce(sub(cols[k][i], cols[k][j]), root, p)
            assert reduce(sub(cols[2][i], cols[2][j]), root, p)
            y = [demand(6, H[worlds[q][0]], t * worlds[q][1]) for q in (i, j)]
            assert any(reduce(sub(a, b), root, p) for a, b in zip(*y, strict=True))
            aliases.append([t, p, root, step, 1 - 2 * k, worlds[i], worlds[j]])
    return {
        "critical": critical_sets,
        "twelve": tests,
        "real": signproof,
        "prefix": aliases,
    }


if __name__ == "__main__":
    save(run())

"""Two simultaneous triangular controllers on all nine mandatory lines per copy."""

from itertools import permutations, product

from ..context.driver.pilot import bits, labels
from .first import subsets
from .priority import decode

F = tuple(map(decode, ("cd", "be", "af", "ce", "cf", "ef", "abc", "ade", "bdf")))
U = (1 << 81) - 1


def mask(p):
    return sum(1 << j for j, f in enumerate(F) if (f & ~p).bit_count() >= 2)


def solve(k):
    V = {p: mask(p) for d in (2, 3) for p in subsets(63, d)}

    def size(p):
        a, b = p
        return sum(
            1 << (i * 9 + j)
            for i in range(9)
            for j in range(9)
            if V[a] >> i & 1 and V[b] >> j & 1
        )

    early = {p: size(p) for p in product(subsets(63, 2), repeat=2)}
    late = {p: size(p) for p in product(subsets(63, 3), repeat=2)}
    options = {
        p: tuple(
            q for q in late if q[0] & p[0] == p[0] and q[1] & p[1] == p[1] and late[q]
        )
        for p in early
    }
    lower = {m: tuple(p for p, r in early.items() if m & r) for m in bits(U)}
    visited = set()
    calls = 0
    best = 999
    groups = {}
    transforms = []
    for t in permutations(("cd", "eb", "fa")):
        table = dict(zip("cdebfa", "".join(t), strict=True))
        transforms.append({p: decode("".join(table[x] for x in labels(p))) for p in V})
    proof = None

    def minimum(P):
        cand = {late[q]: q for p in P for q in options[p]}
        keys = []
        for m in sorted(cand, key=int.bit_count, reverse=True):
            if all(m & z != m for z in keys):
                keys.append(m)
        import z3

        solver = z3.SolverFor("QF_FD")
        variables = [z3.Bool(f"x{j}") for j in range(len(keys))]
        for b in bits(U):
            solver.add(
                z3.Or([v for v, m in zip(variables, keys, strict=True) if m & b])
            )
        answer = None
        for target in range(16, 8, -1):
            solver.add(z3.AtMost(*variables, target))
            status = solver.check()
            if status == z3.unsat:
                break
            assert status == z3.sat
            M = solver.model()
            answer = [
                m for v, m in zip(variables, keys, strict=True) if z3.is_true(M[v])
            ]
            covered = 0
            for m in answer:
                covered |= m
            assert len(answer) <= target and covered == U
        assert answer is not None
        return [[next(p for p in P if cand[m] in options[p]), cand[m]] for m in answer]

    def visit(P, rest):
        nonlocal calls, best, proof
        if P in visited:
            return
        visited.add(P)
        if not rest:
            calls += 1
            if len(P) < k:
                raise AssertionError
            canonical = min(
                tuple(sorted((a[x], b[y]) if j else (b[y], a[x]) for x, y in P))
                for a, b, j in product(transforms, transforms, range(2))
            )
            if canonical in groups:
                groups[canonical][0] += 1
                return
            answer = minimum(canonical)
            groups[canonical] = [1, len(answer)]

            if len(answer) < best:
                best = len(answer)
                proof = [
                    [list(map(labels, p)), list(map(labels, q))] for p, q in answer
                ]
        elif len(P) < k:
            pool = min((lower[b] for b in bits(rest)), key=len)
            if len(P) == k - 1:
                pool = [p for p in pool if early[p] & rest == rest]
            for p in pool:
                visit(P | {p}, rest & ~early[p])

    visit(frozenset(), U)
    return {
        "orbits": [[p, v] for p, v in sorted(groups.items())],
        "visits": len(visited),
        "covers": calls,
        "price": best,
        "paths": proof,
    }


def run(times, inputs):
    return solve(4)

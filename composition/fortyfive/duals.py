"""Shared linear rejections over all presentations, with a two-test certificate."""

from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

from .common import get


def run(times, inputs):
    # Export the complete families during the independently checked traversal.
    root = Path(__file__).parent
    summary = get("large", inputs)
    out = []
    with TemporaryDirectory() as d:
        path = Path(d)
        check_call(
            [
                "g++",
                "-std=c++20",
                "-march=native",
                "-O3",
                "-DEXPORT_STATES",
                root / "pilots/large.cpp",
                "-o",
                path / "dump",
            ]
        )
        for row, (i, a, v, move, (_, _, terms)) in zip(
            summary["cases"], get("lift"), strict=True
        ):
            if row["common_dual"]:
                continue
            entries = [t[a:] + t[:a] for t in terms]
            (path / "in").write_text(" ".join(map(str, [i, v] + sum(entries, []))))
            with (path / "in").open() as f, (path / "data").open("wb") as g:
                check_call([path / "dump"], stdin=f, stdout=g)

            def outer(t):
                return sum((t >> 9) << (9 * j) for j in range(9) if t >> j & 1)

            goal = 0
            for x, y, z in entries:
                if x & (v & -v):
                    goal ^= outer(y | (z << 9))
            out.append([i, a, *analyze(path / "data", row, goal, outer)])
    return out


def analyze(path, row, goal, outer):
    import numpy as np

    raw = np.fromfile(path, dtype=np.uint32).reshape(-1, 14) >> 9
    assert len(raw) == row["states"]
    pairs = np.flatnonzero(np.bincount(raw.ravel()))
    lookup = np.zeros(max(pairs) + 1, dtype=np.uint16)
    lookup[pairs] = np.arange(len(pairs))
    rows = lookup[raw]
    del raw
    V = list(map(outer, map(int, pairs)))
    assert sum(bool(v) for v in V) == row["outer_pairs"]

    def dual(ids):
        piv = {}

        def reduce(q):
            while q and q.bit_length() in piv:
                q ^= piv[q.bit_length()]
            return q

        for i in ids:
            w = reduce(V[i])
            if w:
                piv[w.bit_length()] = w
        z = reduce(goal)
        if not z:
            return None
        test = 1 << (z.bit_length() - 1)
        for j in sorted(piv):
            if (test & piv[j]).bit_count() % 2:
                test |= 1 << (j - 1)
        assert (test & goal).bit_count() % 2
        return test

    assert dual(range(len(pairs))) is None
    # Greedy shared storage, followed by a fixed first-match replay.
    tests = []
    bills = []
    remaining = rows
    while len(remaining):
        test = dual(remaining[0])
        assert test
        tests.append(test)
        rejected = np.array([(test & x).bit_count() % 2 for x in V], dtype=bool)
        remaining = remaining[rejected[remaining].any(axis=1)]
        bills.append(len(remaining))
    # If a test fails on v, its partner must annihilate every
    # generator that ever appears with v.
    adjacency = np.zeros((len(V), len(V)), dtype=np.bool_)
    for j in range(14):
        for k in range(j, 14):
            adjacency[rows[:, j], rows[:, k]] = True
    adjacency |= adjacency.T
    forced = [i for i, t in enumerate(adjacency) if dual(np.flatnonzero(t)) is None]
    lower = 2 + int(dual(forced) is None)

    # Separate compatible evaluations. X may use only columns whose
    # entire neighbourhood Y annihilates. A failed trial produces a
    # concrete expansion of the goal in the remaining columns.
    def bits(m):
        while m:
            h = m & -m
            yield h.bit_length() - 1
            m ^= h

    def conflict(mask):
        piv = {}

        def reduce(q, r):
            while q and q.bit_length() in piv:
                a, b = piv[q.bit_length()]
                q ^= a
                r ^= b
            return q, r

        for i in bits(mask):
            q, r = reduce(V[i], 1 << i)
            if q:
                piv[q.bit_length()] = q, r
        z, r = reduce(goal, 0)
        if z:
            return 0
        assert r
        return r

    def pack(a):
        return int.from_bytes(np.packbits(a, bitorder="little").tobytes(), "little")

    adj = list(map(pack, adjacency))
    visits = 0
    pair = None

    def search(taken, skipped):
        nonlocal visits, pair
        visits += 1
        if visits > budget:
            raise OverflowError
        if conflict(taken):
            return False
        rest = sum(1 << j for j, t in enumerate(adj) if t & ~taken)
        choices = conflict(rest | skipped)
        if not choices:
            pair = [dual(bits(rest | skipped)), dual(bits(taken))]
            return True
        options = sorted(
            bits(choices & ~skipped),
            key=lambda j: (adj[j] & ~taken).bit_count(),
            reverse=(trial == 1),
        )
        if trial >= 2:
            rng.shuffle(options)
        for j in options:
            if search(taken | adj[j], skipped):
                return True
            skipped |= 1 << j
        return False

    from random import Random

    rng = Random(45)
    for trial in range(2):
        budget = visits + 128
        try:
            if search(0, sum(1 << int(i) for i in forced)):
                tests = pair
                bills = []
                remaining = rows
                for test in tests:
                    rejected = np.array(
                        [(test & x).bit_count() % 2 for x in V], dtype=bool
                    )
                    remaining = remaining[rejected[remaining].any(axis=1)]
                    bills.append(len(remaining))
                assert not len(remaining)
            else:
                lower = 3
            break
        except OverflowError:
            pass
    # Solve the remaining dictionary by adding consistency clauses on
    # actual offending states. Each matrix evaluation is an XOR circuit.
    audit = []
    if len(tests) > lower:
        from functools import cache

        from pysat.formula import IDPool
        from pysat.solvers import Solver

        for n in range(lower, len(tests)):
            ids = IDPool()
            with Solver(name="cadical195") as sat:

                @cache
                def literal(j, x):
                    u = ids.id((j, x))
                    if not x:
                        sat.add_clause([-u])
                    elif x & (x - 1):
                        a = literal(j, x & -x)
                        b = literal(j, x & (x - 1))
                        for L in [[a, b, -u], [-a, b, u], [a, -b, u], [-a, -b, -u]]:
                            sat.add_clause(L)
                    return u

                for j in range(n):
                    sat.add_clause([literal(j, goal)])
                # Choose a side for the first state by symmetry.
                for i in rows[0]:
                    sat.add_clause([-literal(0, V[i])])
                if n == 2:
                    for i, t in enumerate(adj):
                        a = literal(0, V[i])
                        for k in bits(t):
                            sat.add_clause([-a, -literal(1, V[k])])
                lits = np.array([[literal(j, x) for x in V] for j in range(n)])
                for it in range(512):
                    sat.conf_budget(30000)
                    ok = sat.solve_limited()
                    if ok is None:
                        break
                    if not ok:
                        lower = n + 1
                        break
                    positive = set(t for t in sat.get_model() if t > 0)
                    solution = [
                        sum(
                            1 << k for k in range(81) if ids.id((j, 1 << k)) in positive
                        )
                        for j in range(n)
                    ]
                    assert all((test & goal).bit_count() % 2 for test in solution)
                    failures = rows
                    counts = []
                    for test in solution:
                        bad = np.array(
                            [(test & x).bit_count() % 2 for x in V], dtype=bool
                        )
                        failures = failures[bad[failures].any(axis=1)]
                        counts.append(len(failures))
                    if not len(failures):
                        tests = solution
                        bills = counts
                        break
                    assert n > 2
                    for row0 in failures[:: 1 + len(failures) // 500]:
                        clause = []
                        for j in range(n):
                            a = ids.id(
                                ("hit", it, int(row0[0]), tuple(map(int, row0)), j)
                            )
                            clause.append(a)
                            for i in row0:
                                sat.add_clause([-a, -int(lits[j, i])])
                        sat.add_clause(clause)
                audit.append([n, it, ok, ids.top, sat.nof_clauses()])
                if n == 2 and ok is False:
                    # Independent solver with native CNF constructed
                    # from the linear equations and the same adjacency.
                    with Solver(name="glucose42") as verify:
                        for j in range(2):
                            verify.add_clause([literal(j, goal)])
                            for x in [goal, *V]:
                                while x and x & (x - 1):
                                    a, b, u = (
                                        literal(j, x & -x),
                                        literal(j, x & (x - 1)),
                                        literal(j, x),
                                    )
                                    for l in (1, -1):
                                        for r in (1, -1):
                                            verify.add_clause(
                                                [l * a, r * b, -l * r * u]
                                            )
                                    x &= x - 1
                        for i, t in enumerate(adj):
                            if not V[i]:
                                continue
                            for k in bits(t):
                                if V[k]:
                                    verify.add_clause(
                                        [-literal(0, V[i]), -literal(1, V[k])]
                                    )
                        assert not verify.solve()
                if len(tests) == lower:
                    break
    return [len(V), lower, len(forced), tests, bills, visits, audit]

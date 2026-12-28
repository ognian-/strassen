"""All-length causal advice under one lie shared by advice and replies."""

from functools import cache
from itertools import chain

from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver

from ..fiftyfive.windowerrors import linear, two
from ..fortyseven.common import past

N = 13


@cache
def assignment(n, e, f, q, repeat):
    if e + f > (1, 1, 1, 2, 2, 4, 8)[n]:
        return
    if not repeat and n < 5:
        return
    if q == 0:
        return
    if repeat and (n + 2) * N > (q + 1) * (1 << n):
        return
    if q == 1 and n < 6:
        return
    if repeat and q == 1:
        return assignment(n, e, f, q, False)
    if n == 6 and q == 1 and e > 1:
        return  # two-isolated obstruction verified in LV
    cap = (q + 1) // 2 if repeat else 1
    cap = min(N - e - f + 1, cap)
    nums = range(1 << n)
    pool = IDPool()
    E = [pool.id() for w in nums]
    T = [pool.id() for w in nums]
    X = [[pool.id() for _ in range(cap)] for w in nums]
    with Solver(name="cadical195") as s:

        def add(L, k):
            if k < len(L):
                s.append_formula(CardEnc.atmost(L, k, vpool=pool).clauses)

        for w in nums:
            s.add_clause([-E[w], -T[w]])
            for y in E[w], T[w]:
                s.add_clause([-y, X[w][0]])
            for i in range(1, cap):
                s.add_clause([-X[w][i], X[w][i - 1]])
            if cap > 1:
                s.add_clause([-E[w], -X[w][1]])
            for j in nums:
                if w != j and (w ^ j).bit_count() <= 2:
                    s.add_clause([-E[w], -X[j][0]])
                    if w < j:
                        s.add_clause([-T[w], -T[j]])
                if not repeat and w < j and (w ^ j).bit_count() == 1:
                    s.add_clause([-X[w][0], -X[j][0]])
            near = [x for i in range(n) for x in X[w ^ (1 << i)]]
            if repeat:
                add(2 * X[w] + near, q + 1)
            else:
                add(near, q + 1)
        if e:
            s.add_clause([E[0]])
        else:
            s.add_clause([T[0]])
        if e + f > 1:
            s.add_clause([(E if e > 1 else T)[(1 << j) - 1] for j in range(3, n + 1)])
        for k, L in ((e, E), (f, T), (N, list(chain.from_iterable(X)))):
            s.append_formula(CardEnc.equals(L, k, vpool=pool).clauses)
        if not s.solve():
            return
        yes = set(s.get_model())
        result = [i for i in nums if E[i] in yes]
        result += [
            i for i in nums for j in X[i][int(E[i] in yes or T[i] in yes) :] if j in yes
        ]
        result += [i for i in nums if T[i] in yes]
        return result


def front(n, e, f, repeat):
    if n == 7:
        return [0, linear(7)[:N]]
    if e + f > (1, 1, 1, 2, 2, 4, 8)[n]:
        return None
    maximum = 25 if repeat else n - 1
    if n < 5 and not repeat:
        return None
    if n == 6 and e <= 1 and e + f <= 8:
        words = assignment(n, e, f, 1, repeat)
        assert words
        return [1, words]
    if repeat and n == 6 and e >= 2 and e + f <= 8:
        maximum = 2 * (N - e - f + 1) + N - 1
        maximum = min(maximum, 25)
    for q in range(max(1, ((n + 2) * N - 1) // (1 << n) if repeat else 1), maximum + 1):
        words = assignment(n, e, f, q, repeat)
        if words:
            return [q, words]
    return None


def step(clean, spent, answer):
    first = min((*clean, *spent))
    A = tuple(d for d in clean if (d == first) == answer)
    B = tuple(
        sorted(
            [d for d in spent if (d == first) == answer]
            + [d for d in clean if (d == first) != answer]
        )
    )
    return A, B


@cache
def solve(clean, spent, repeat):
    D = sorted([*clean, *spent])
    if len(D) <= 1:
        return 0
    assert repeat or not clean
    outcomes = []
    for a in (True, False):
        C, S = step(clean, spent, a)
        if not repeat and len(C) + len(S) > 1:
            assert D[0] not in C + S
        outcomes.append(solve(C, S, repeat))
    q = 1 + max(outcomes)
    assert q == len(D) + len(clean) - 1
    return q


def certify(words, n, e, f, repeat):
    assert len(words) == N and all(0 <= a < 1 << n for a in words)
    peak = 0
    for received in range(1 << n):
        C = tuple(i for i, w in enumerate(words) if w == received)
        S = tuple(i for i, w in enumerate(words) if (w ^ received).bit_count() == 1)
        D = sorted([*C, *S])
        assert all(e <= i < N - f for i in D[:-1])
        peak = max(peak, solve(C, S, repeat))
    return peak


def run(times, inputs):
    # All intervals represented by e dates before and f dates strictly after
    # their usable cuts. Empty windows need a clean code for the whole family.
    roster = []
    for e in range(N - 1):
        for f in range(1, N - e):
            results = []
            for n in range(8):
                out = []
                for repeat in (False, True):
                    answer = front(n, e, f, repeat)
                    if answer is not None:
                        q, words = answer
                        assert q == certify(words, n, e, f, repeat)
                    out.append(answer)
                results.append(out)
            assert all(x is None or x[0] > 1 for x in results[5])
            roster.append([e, f, results])
    lv = past(55, "windowerrors")
    checks = two()
    assert checks == lv["isolated_two"]
    costs = past(55, "windowcost")["models"]
    control = [
        [m, *[costs[m][0][0][k][:3] for k in (1, 6)]]
        for m in (
            "advance_free",
            "current_free",
            "current_bit",
            "current_one",
            "current_all",
        )
    ]
    return {
        "windows": roster,
        "empty": linear(7)[:N],
        "prior": checks,
        "letters": control,
    }

"""One physical sender can condition its deadline on a live pilot."""

from collections import defaultdict
from itertools import product

from pysat.solvers import Solver

from ..sixtyone.renewal_marks import subjects
from ._write import emit


def ratios(p, cols, amplitude):
    lines = []
    for tag, row in subjects(p, p == 17):
        data = [row[c] for c in cols] + [amplitude]
        for j in range(len(data)):
            lines.append((tag, j != len(cols), tuple(data[:j] + data[j + 1 :])))
    bags = defaultdict(list)
    for tag, live, v in lines:
        for i in range(1, p):
            bags[tuple(sorted(t * i % p for t in v))].append((tag, live, i))
    # Homogeneous in the gain. Start at unit gain.
    R = set()
    M = set()
    for tag, live, v in lines:
        for t, h, i in bags[tuple(sorted(v))]:
            if tag == t:
                continue
            assert live or h
            if live:
                (R if h else M).add(i)
    return sorted(R), sorted(M)


def tariff(p, R, M, mode, blind=False):
    for w in range(1, p + 1):
        with Solver(name="g3") as S:
            colors = list(range(2 * w))
            if mode == "early":
                colors = colors[:w]
            elif mode == "late":
                colors = colors[w:]

            def var(i, c, w=w):
                return 1 + 2 * w * ((min(i, p - i) if blind else i) - 1) + c

            for i in range(1, p):
                S.add_clause([var(i, c) for c in colors])
                # Introduce exchangeable colours in order of first use. Late w
                # is reserved for absence and has its own role.
                for c in colors:
                    if c not in (0, w, w + 1):
                        S.add_clause(
                            [-var(i, c)] + [var(h, c - 1) for h in range(1, i)]
                        )
                    for a in colors:
                        if a < c:
                            S.add_clause([-var(i, c), -var(i, a)])
            for i in range(1, p):
                for r in R:
                    for c in colors:
                        S.add_clause([-var(i, c), -var(i * r % p, c)])
                for r in M:
                    for c in colors:
                        S.add_clause([-var(i, min(c, w)), -var(i * r % p, c)])
            if S.solve():
                v = set(S.get_model())
                return w, [
                    next(c for c in colors if var(i, c) in v) for i in range(1, p)
                ]
    return None


def run():
    data = []
    for p, cols in [(13, [4, 5]), (17, [0, 5, 5, 7, 11])]:
        arms = []
        for a in range(1, p):
            r, m = ratios(p, cols, a)
            plans = [
                tariff(p, r, m, t, blind)
                for t, blind in [
                    ("early", False),
                    ("late", False),
                    ("adaptive", False),
                    ("adaptive", True),
                ]
            ]
            w, v = plans[2]
            bags = {}
            for tag, row in subjects(p, p == 17):
                values = [row[i] for i in cols] + [a]
                for i, j in product(range(1, p), range(len(values) + 1)):
                    c = v[i - 1]
                    msg = w if c >= w and j == len(cols) else c
                    key = (
                        tuple(sorted(x * i % p for x in values[:j] + values[j + 1 :])),
                        msg,
                    )
                    assert bags.setdefault(key, tag) == tag
            arms.append(
                {"a": a, "both": r, "mixed": m, "plans": plans, "bags": len(bags)}
            )
        data.append({"p": p, "positions": cols, "arms": arms})
    return data


if __name__ == "__main__":
    emit(run)

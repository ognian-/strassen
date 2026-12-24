"""Commit some omission positions before the final choice of matching."""

from collections import Counter
from itertools import combinations

from ..fortyeight.transport import run as match
from .common import cover


def run(times, inputs):
    result = match(times, inputs, True)
    cases = result["rows"]

    def norm(a):
        return min(a, a ^ 11)

    def feasible(row, P):
        _a, _b, _, _, s, t = row
        return Counter(norm(v) for i, v in enumerate(t) if i not in P) <= Counter(
            map(norm, s)
        )

    answers = []
    for n in (1, 2, 3):
        F = [
            {p for p in combinations(range(len(r[-1])), n) if feasible(r, p)}
            for r in cases
        ]
        if not all(F):
            answers.append([n, list(map(len, F)), None])
            continue
        policies = []
        for modes in ((), (0,), (1,)):
            by = {}
            for i, r in enumerate(cases):
                by.setdefault(tuple(tuple(r[4 + h]) for h in modes), []).append(i)
            for k in range(n + 1):
                cols = []
                for block in by.values():
                    S = [F[i] for i in block]
                    common = set.intersection(
                        *[{p for t in s for p in combinations(t, k)} for s in S]
                    )
                    if not common:
                        break
                    choices = []
                    for prefix in sorted(common):
                        offers = cover(
                            [
                                {
                                    tuple(i for i in t if i not in prefix)
                                    for t in s
                                    if set(prefix) <= set(t)
                                }
                                for s in S
                            ]
                        )
                        choices.append([len(offers), prefix, offers])
                    cols.append([block, len(common), min(choices)])
                else:
                    policies.append(
                        [
                            modes,
                            k,
                            n - k,
                            max((v[2][0] - 1).bit_length() for v in cols),
                            cols,
                        ]
                    )
        # Permit swaps of an entire tentative omission set, with the bill
        # counting positions withdrawn. A late message chooses the actual set.
        radius = []
        for edits in range(n + 1):
            trials = []
            for p in combinations(range(15), n):
                m = cover([{t for t in s if len(set(p) - set(t)) <= edits} for s in F])
                if m:
                    trials.append([len(m), p, m])
            radius.append([edits, len(trials), min(trials, default=None)])
        answers.append([n, list(map(len, F)), policies, radius])
    return answers

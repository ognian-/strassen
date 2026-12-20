"""Short coefficient prefixes for an undisclosed continuation of a normalized edit."""

import json
from collections import Counter
from itertools import product
from time import perf_counter

from ..twentysix import jets as prior
from .common import get


def rule(a, b, j, p, k, repeat):
    # As in XXVI, zero denotes no change at any positive degree.
    if p == 3:
        return j if (a + b) % 3 == 0 and (k == 1 or a % 3) else 0
    if (a + b) % 2:
        return 2
    if a % 2:
        if repeat:
            return 0
        return prior.old.prediction(a, b, j, 2, k, 1, 0) or 1
    z = (a // 2 % 2) + (b // 2 % 2)
    if repeat:
        return 2 if (z == 1) != (k == 1) else 0
    d = (j + 1) & -(j + 1)
    w = d if d <= j else 2
    if k >= 2:
        return [1, w + 1 if d <= j else 2, 2][z]
    f = 3 if d == 2 else 2
    return [w, max(w, f), f][z]


def shortest(observations):
    # Terminal digit, original digit and operation.
    out = []
    for index in (0, 1, 2):
        lookup = {}
        need = 0
        evidence = None
        for v in observations:
            for i in range(len(v[0]) + 1):
                t = lookup.setdefault(v[0][:i], v)
                if t[index] != v[index] and i + 1 > need:
                    need = i + 1
                    evidence = [t, v]
        if need > len(observations[0][0]):
            need = -1
        out.append([need, evidence])
    return out


def trials(x, j, p, k, repeat):
    letters = [u for u in product(range(p), repeat=2) if not repeat or u[0] == u[1]]
    prior_digits = {}

    def vector(t):
        if t not in prior_digits:
            prior_digits[t] = prior.digits(x, j, p, k, t)[1][1:]
        return prior_digits[t]

    rows = []
    for t in letters:
        v = vector(t)
        for u in letters:
            z = prior.add(t, u)
            r = prior.add(t, u, p)
            assert vector(r) == v
            rows.append((vector(z), v, 0, t, u))
            rows.append((vector(r), v, 1, t, u))
        scale = prior.digits(tuple(p * a for a in x), j, p, k + 1, t)[1][1:]
        rows.append((scale, v, 2, t, None))
        lifted = (t[0] - p, t[1] - p if repeat else t[1] + p)
        assert vector(lifted) == v
        assert prior.digits(tuple(p * a for a in x), j, p, k + 1, lifted)[1][1:] == scale
    answers = shortest(rows)
    want = rule(*x, j, p, k, repeat)
    assert answers[0][0] == want and answers[2][0] == -1
    assert answers[1][0] == (-1 if any(any(r[1]) for r in rows) else 0)
    return answers, len(rows), len({r[0] for r in rows})


def run(times, inputs):
    t = perf_counter()
    before = get("jets")
    # Keep all signed, scale and jump checks of the prior driver.
    assert json.loads(json.dumps(prior.run({}, inputs))) == before
    exposed = sum(
        n
        for row in before["records"]
        if row["p"] == 2 and row["j"] in (3, 9, 27)
        for (r, old, new, seen), n in row["scale"]
        if r == 1 and not old and new
    )
    assert exposed == 1056
    times["controls"] = perf_counter() - t
    tests = []
    for p in (2, 3):
        start = perf_counter()
        for j, k in product((3, 9, 27, 5, 7, 15, 23) if p == 2 else (3, 9, 27), (1, 2, 4)):
            families = []
            for same in (False, True):
                counts = Counter()
                examples = {}
                for x in product(prior.old.old.VALUES, repeat=2):
                    ans, total, classes = trials(x, j, p, k, same)
                    key = tuple(y[0] for y in ans)
                    counts[key, classes] += 1
                    examples.setdefault(key, (x, ans))
                families.append(
                    dict(
                        repeated=same,
                        hist=sorted(counts.items()),
                        witness=sorted(examples.items()),
                        per_pair=total,
                    )
                )
            tests.append(dict(j=j, p=p, k=k, families=families))
        times[str(p)] = perf_counter() - start
    return dict(exposed=exposed, tests=tests)

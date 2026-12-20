"""Separate a coupled response into its two actual summands with minimum extra readings."""

from collections import Counter
from fractions import Fraction

from ..campaign22 import ARCHIVE
from ..twentytwo.witness import dot, echelon, features, rank


def recover(rows, readings):
    """Solve from an independent measurement list with free coordinates zero."""
    aug = echelon([list(v) + [y] for v, y in zip(rows, readings, strict=True)])
    x = [Fraction(0)] * len(rows[0])
    for h, (_, line) in sorted(aug.items(), reverse=True):
        x[h] = line[-1] - dot(line[:-1], x)
    assert all(dot(v, x) == y for v, y in zip(rows, readings))
    return x


def pair(a, b, i, j):
    n = len(a[0])
    # The unknowns are the coefficients in independent generating rows of each space.
    a = [a[k] for k, _ in echelon(a).values()]
    b = [b[k] for k, _ in echelon(b).values()]
    true = [(1 if (k + i) % 2 else -1) * (k + j + 1) for k in range(len(a) + len(b))]
    joint = [list(row) for row in zip(*(a + b))]
    left = [v[: len(a)] + [0] * len(b) for v in joint]
    all_rows = joint + left
    observed = [dot(row, true) for row in all_rows]
    assert all(
        observed[h] == observed[n + h] + dot(joint[h][len(a) :], true[len(a) :])
        for h in range(n)
    )
    ids = sorted(k for k, _ in echelon(all_rows).values())
    m = n // 2
    initial = rank(joint[:m])
    common = len(a) + len(b) - rank(joint)
    assert len(ids) == len(true)
    assert sum(k < m for k in ids) == initial and sum(k >= n for k in ids) == common
    decoded = recover([all_rows[k] for k in ids], [observed[k] for k in ids])
    assert decoded == true
    # Delete one new observation. The homogeneous solution is invisible on all
    # other selected rows but changes at least one summand.
    extra = [k for k in ids if k >= m]
    example = None
    if extra:
        last = extra[-1]
        null = recover([all_rows[k] for k in ids], [int(k == last) for k in ids])
        diff = [dot(row, null) for row in all_rows]
        assert not any(diff[:m]) and diff[last] and any(diff)
        example = [list(map(str, null)), list(map(str, diff))]
    return dict(
        first=initial,
        intrinsic=common,
        extra=extra,
        dimension=len(ids),
        address=[i, j],
        observed=observed,
        ambiguity=example,
    )


def run(times, inputs):
    result = {}
    for name, p in features(ARCHIVE).items():
        n = len(p[0][0])
        stack = sum(p, [])
        single = max(p, key=rank)
        order = single + stack
        piv = sorted(i for i, _ in echelon(order).values())
        selected = [order[i] for i in piv]
        z = [k * k - 3 for k in range(n)]
        x = recover(selected, [dot(row, z) for row in selected])
        assert all(dot(row, x) == dot(row, z) for row in order)
        groups = []
        for shift in [0, 1, len(p) // 2]:
            hist = Counter()
            witnesses = {}
            plans = []
            for i, a in enumerate(p):
                j = (i + shift) % len(p)
                b = p[j]
                q = pair(a, b, i, j)
                tag = q["first"], q["intrinsic"], len(q["extra"])
                hist[tag] += 1
                plans.append(q["extra"])
                witnesses.setdefault(tag, q)
            groups.append(
                dict(
                    shift=shift,
                    hist=sorted(hist.items()),
                    examples=list(witnesses.values()),
                    plans=plans,
                )
            )
        result[name] = dict(
            best=p.index(single),
            pooled=len(piv),
            added=[
                divmod(i - len(single), len(single)) for i in piv if i >= len(single)
            ],
            solution=list(map(str, x)),
            offsets=groups,
        )
    return result

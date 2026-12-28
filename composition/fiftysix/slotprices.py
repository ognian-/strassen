"""LVI. Continuous comparison of a permanent, first-answer and dynamic register."""

from functools import cache

import z3

from ..fortyseven.common import get, past

REQUIRES = ("registerfee",)


def eligibility(mask, previous):
    early = mask & 24
    all_slots = early if previous else mask & 56
    fixed = all_slots.bit_count() <= 1
    answer = not (mask & (128 if previous else 64))
    assert not fixed or answer
    pure = (mask & 7).bit_count() <= 1
    return {
        "none": not (mask & 56),
        "latest": not early,
        "fixed": fixed,
        "first": answer,
        "dynamic": True,
        "earlyfree": not early or pure,
        **{str(i): not all_slots & ~(4 << i) for i in [1, 2, 3]},
    }


def comparisons(plans, previous, k):
    r, w, p, t, u, h = z3.Reals("release waiver preload lookup write disclosure")
    variables = (r, w, p, t, u, h)
    v = 0 if previous else u
    solver = z3.Solver()
    solver.add([x >= 0 for x in variables])

    @cache
    def bound(b, i, j, l, s, y, z):
        return b + i * r + j * w + l * p + s * t + y * u + z * v + h <= 18

    costs = [z3.And([bound(*v0) for v0 in V]) for _, _, _, V, _ in plans]
    allowed = [eligibility(mask, previous) for _, _, mask, _, _ in plans]
    rows = list(zip(costs, allowed, plans, strict=True))

    @cache
    def can(m, e, key):
        return z3.Or(
            [f for f, permit, (a, d, *_) in rows if a <= m and d <= e and permit[key]]
        )

    def difference(m, key, control):
        conditions = []
        for d in sorted(
            {
                d
                for _, permit, (a, d, *_) in rows
                if a <= m and permit[key] and not permit[control]
            }
        ):
            candidates = [
                f
                for f, permit, (a, e, *_) in rows
                if a <= m and e == d and permit[key] and not permit[control]
            ]
            conditions.append(z3.And(z3.Or(candidates), z3.Not(can(m, d, control))))
        return z3.Or(conditions)

    def exists(*args):
        verdict = solver.check(*args)
        assert verdict in (z3.sat, z3.unsat)
        return verdict == z3.sat

    pairs = [
        ("first", "fixed"),
        ("dynamic", "first"),
        ("dynamic", "fixed"),
        ("dynamic", "earlyfree"),
        ("dynamic", "latest"),
        ("latest", "none"),
        *(("dynamic", str(i)) for i in [1, 2, 3]),
    ]
    report = {}
    for m in range(7):
        row = {}
        mixed = difference(m, "dynamic", "earlyfree")
        proposed = z3.And(
            h == 0,
            r > 1,
            r + t + u <= 2,
            z3.Or(
                z3.And(m == 1, z3.Or(r + w + u <= 2, w + p + u <= 2)),
                z3.And(m == 2, w + u <= 2),
                z3.And(m == 3, w > 1, z3.Or(z3.And(u == 0, w <= 4), w + u <= 2)),
            ),
        )
        assert not exists(mixed != proposed), (previous, m, solver.model())
        for key, control in pairs:
            diff = difference(m, key, control)
            if not exists(diff):
                continue
            flags = [exists(diff, q) for q in (u > 0, h > 0, t > 0)]
            flags += [exists(diff, can(m, 999, control)), exists(diff, u > 0, h > 0)]
            row[key + ">" + control] = flags
        if row:
            report[str(m)] = row
    return report


def envelope(plans, old):
    r, w, p, t, u, h = z3.Reals("release waiver preload lookup write disclosure")
    solver = z3.Solver()
    solver.add([x >= 0 for x in (r, w, p, t, u, h)])

    @cache
    def atom(b, x, y, z, j, k):
        return b + x * r + y * w + z * p + j * t + k * u + h <= 18

    def upper(V):
        return z3.And([atom(*v[:5], v[5] + v[6]) for v in V])

    def lower(V):
        return z3.And([atom(*v, v[-1]) for v in V])

    rows = []
    for i, ((m, e, f, V, W), (a, d, g, T, j)) in enumerate(
        zip(old, plans, strict=True)
    ):
        assert j == i and m == a and d == e
        assert f == ((g & 7) | (8 if g & 56 else 0) | (16 if g & 24 else 0))
        fixed = (g & 56).bit_count() <= 1
        if not (g & 24):
            assert [v[:5] for v in T] == V
            assert all(v[4] == v[6] and v[5] == 0 for v in T)
        rows.append((m, e, f, lower(V), upper(T) if fixed else None))
    selected = []
    for i, (m, e, f, L, X) in enumerate(rows):
        if not (f & 16):
            continue
        alternative = [
            U
            for a, d, g, _, U in rows
            if U is not None and a <= m and d <= e and not g & ~f
        ]
        assert solver.check(L, z3.Not(z3.Or(alternative))) == z3.unsat
        need_other = X is None or solver.check(L, z3.Not(X)) == z3.sat
        selected.append([i, len(alternative), need_other])
    return {"rows": len(rows), "early": selected}


def run(times, inputs):
    result = {}
    old = past(55, "receipts")["rules"]
    for k, L in get("registerfee", inputs)["rules"].items():
        if k == "drop":
            result[k] = {
                ("separate_previous" if v else "one"): comparisons(L, v, k)
                for v in (False, True)
            }
        else:
            result[k] = envelope(L, old[k]["plans"])
    return result

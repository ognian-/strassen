"""Minimal disagreement sets for the finite Mellin and precision experiment."""

from math import comb
from subprocess import check_output

from ._principal import SENSORS, lean, lists, readings
from ._prioritysets import build


def census(solver, n, all_rows):
    w = lists(n)
    codes, gaps = zip(*(readings(w, j, k) for j, k in SENSORS))
    payload = "\n".join(
        " ".join(map(str, (sum(1 << (x - 1) for x in set(xs)), *row)))
        for xs, row in zip(w, zip(*codes), strict=True)
    )
    out = check_output([solver], input=f"{len(w)}\n{payload}\n", text=True).splitlines()
    disjoint, classes = map(int, out[0].split())
    # Choose the positive half of the reduced difference, then
    # distribute the other side on unused positions.
    count = (
        sum(
            comb(12, t) * comb(n - 1, t - 1) * comb(12 - t + n - 1, n)
            for t in range(1, n + 1)
        )
        // 2
    )
    assert count == disjoint and len(out) == classes + 1
    for m, i, j in sorted(tuple(map(int, z.split())) for z in out[1:]):
        if m not in all_rows:
            all_rows[m] = [w[i], w[j]]
    family = lean(all_rows)
    witnesses = []
    for m in family:
        u, v = all_rows[m]
        a = (1,) * (n - len(u)) + u
        b = (1,) * (n - len(v)) + v
        # The indicator variables are invariant under adding the
        # same labels on both sides.
        assert a != b
        witnesses.append((m, u, v))
    return {
        "size": n,
        "profiles": len(w),
        "pairs": comb(len(w), 2),
        "disjoint": disjoint,
        "new_masks": classes,
        "all_masks": len(all_rows),
        "gaps": gaps,
        "minimal": witnesses,
    }


def run(times, inputs):
    hist = {}
    with build("principal") as solver:
        rows = [census(solver, n, hist) for n in range(1, 7)]
    return {"sensors": SENSORS, "rows": rows}

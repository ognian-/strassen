"""Two contacts after the Pascal merge and a transverse support exchange."""

import argparse
import json
import subprocess
from fractions import Fraction as Q
from pathlib import Path

from ..fiftyfive._proofbox import certify, improve, num
from ..fiftyfour._parametric import Dual, alpha, other, project, test
from ..fiftynine import spiralpascal as old
from ..fiftyseven.movement import read


def track(m, n, u, mode):
    (_g, _r, v), (x, t, c), (_Z, _P, _R, S, L, _K) = old.chart(m, n, u)
    if mode:
        L = project(m, 0)
        t = other(x, L)
    B = project(m + n + u, n + u)
    return (v - m, test(t, c, S), test(t, c, B)), (x, t, c, L, S)


def system(X, first):
    m, n, _w, u = X
    f, A = old.old.system(X[:3], "T", (0, 1))
    # v-m=0 at the tangent release. At the second corner both
    # upper supports agree with x,c fixed by Z,P.
    a = track(Dual(m, 1), Dual(n, 0, 1), Dual(u), not first)[0]
    b = track(Dual(m), Dual(n), Dual(u, 1), not first)[0]
    ids = (1, 0 if first else 2)
    return [*f, *[a[i].a for i in ids]], [[*r, num(0)] for r in A] + [
        [a[i].n, a[i].w, num(0), b[i].n] for i in ids
    ]


def transverse(X):
    n, u = X
    vals = track(Dual(40), Dual(n, 1), Dual(u, 0, 1), 1)[0][1:]
    return [v.a for v in vals], [[v.n, v.w] for v in vals]


def horizontal(X):
    m, u = X
    vals = track(Dual(m, 1), Dual(Q("37.8")), Dual(u, 0, 1), 1)[0][1:]
    return [v.a for v in vals], [[v.n, v.w] for v in vals]


def slopes(X, stage):
    m, n, _w, u = X
    if stage == 4:
        dn = num(0)
        dm = 1
    elif stage == 3:
        dn = num(1)
        dm = 0
    else:
        (_, A) = old.old.system(X[:3], "T", (0, 1))
        a, b, c = A[0]
        d, e, f = A[1]
        dn = (c * d - a * f) / (b * f - c * e)
        dm = 1
    modes = (0, 1) if stage == 1 else (1, 2)
    values = []
    for mode in modes:
        f = track(Dual(m, dm), Dual(n, dn), Dual(u, 0, 1), mode)[0][max(mode, 1)]
        assert f.w.h < 0
        values.append(-f.n / f.w)
    if stage == 1:
        v = track(Dual(m, dm), Dual(n, dn), Dual(u, values[0]), 0)[0][0]
        _, (x, t, c, L, S) = track(m, n, u, 0)
        a = ((2 * m + 1) / (2 * m + 4)).sqrt()
        curvature = (1 + x * t) * 3 / ((1 + a) * (2 * m + 1) * (2 * m + 4) ** 2)
        jump = -(c - alpha(S)) * curvature * v.n**2 / ((alpha(L) - x) * f.w)
        assert (
            jump.l > 0 and (values[0] - values[1]).l <= 0 <= (values[0] - values[1]).h
        )
    else:
        jump = values[1] - values[0]
        assert jump.h < 0
    return [x.report(17) for x in (*values, jump)]


def isolate(i):
    if i == 4:
        F = horizontal
        start = [Q("40.34"), Q("5.003")]
    elif i == 3:
        F = transverse
        start = [Q("37.9"), Q("4.94")]
    else:

        def F(X):
            return system(X, i == 1)

        m, u = map(Q, ("39.56", "5.14") if i == 1 else ("40.724", "5.066"))
        start = [m, *old.old.proposal(m, "T"), u]
    z = improve(start, F, 5)
    X, c = certify(z, F, Q("1e-27"))
    if i == 3:
        X = [num(40), X[0], num(6), X[1]]
    elif i == 4:
        X = [X[0], num(Q("37.8")), num(6), X[1]]
    if i >= 2:
        assert X[0].inside(Q("39.75"), Q("41.125"))
        assert X[1].inside(Q("37.6875"), Q("37.90625"))
        assert X[3].inside(Q("4.8"), Q("5.3"))
    return X, {
        "coordinates": [v.report(20) for j, v in enumerate(X) if i < 3 or j != 2],
        "contraction": c,
        "slopes": slopes(X, i),
    }


def anchors(box):
    q = [round(Q(sum(v.report(20)), 2 * 10**13)) for v in box]
    for v, z in zip(box, q, strict=True):
        assert v.inside(Q(z - 1, 10**7), Q(z + 1, 10**7))
    return q


def run(binary):
    # Re-isolate the primary historical merge and both LIX sections.
    historic = read("spiralpascal", 59)
    for m in ["30.73", "30.75"]:
        assert json.loads(json.dumps(old.section(Q(m)))) in historic["sections"]
    assert read("movement_pascal", 57)["control"] == read("jumplens", 56)["vertices"]
    archive = read("movement_pascal", 58)["events"]
    for j, item in enumerate(archive[:-1]):
        _, c = certify(
            [Q(a + b, 2 * 10**23) for a, b in item["coordinates"]],
            lambda X, j=j: old.old.system(X, "H", (0, 1, 2 + j)),
            Q("1e-21"),
        )
        assert c == historic["roots"][j]
    start = archive[-1]
    y, _ = certify(
        [Q(a + b, 2 * 10**23) for a, b in start["coordinates"]],
        lambda X: old.old.system(X, "T", (0, 1, 4)),
        Q("1e-21"),
    )
    assert old.event(y) == historic["slopes"]
    values = [anchors([*y, y[-1]])]
    records = []
    for i in (1, 2, 3, 4):
        X, record = isolate(i)
        records.append(record)
        if i == 4:
            continue
        if i == 3:
            X = [2 * X[1] - 37, *X[1:]]
        values.append(anchors(X))
    message = " ".join(str(a) for row in values for a in row)
    lines = subprocess.check_output(
        [binary], input=message + "\n", text=True
    ).splitlines()
    tiles, guard, wall, *slopes_2d = map(int, lines.pop().split())
    assert tiles == 176 * 28 and min(guard, wall) > 0 and slopes_2d[-1] < 0
    reports = []
    for line, expected in zip(
        lines, ([1, 1, 0], [0, 1, 1], [0, 0, 1], [1, 0, 0], [1, 0, 0]), strict=True
    ):
        k, lo, hi, count, contract, *row = map(int, line.split())
        assert row[:3] == expected
        assert contract < 10**8 and min(row[3:-10]) > 0 and row[-5] < 0
        reports.append(
            {
                "chart": k,
                "index_128": [lo, hi],
                "slabs": count,
                "bound": contract,
                "meets": row[:3],
                "guards": row[3:-10],
                "rates": [
                    row[j : j + 2] if j != -2 else row[j:] for j in range(-10, 0, 2)
                ],
            }
        )
    return {
        "events": records,
        "cover": reports,
        "anchors": values,
        "rectangle": {
            "tiles": tiles,
            "guards": guard,
            "wall": wall,
            "partial_and_peak": [slopes_2d[j : j + 2] for j in range(0, 10, 2)],
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--bin", required=True)
    a = p.parse_args()
    Path(a.out).write_text(json.dumps(run(a.bin), sort_keys=True, indent=2) + "\n")

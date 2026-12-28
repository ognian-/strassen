"""Pay to identify exact survivor sets before grade and tariff disclosure."""

from fractions import Fraction

import numpy as np

from ..fiftyfive._grades import controls, historical, ledger, options, price, windows
from ..fiftyfive.gradebook import bind
from ..fiftyfive.gradechanges import game, info, rotations
from ..fiftyfour.firstcap import solve_game
from ..fortyseven.common import past

GRADES = (90, 91, 92, 95, 98, 99)


def pack(S):
    return [
        int.from_bytes(row.tobytes(), "little")
        for row in np.packbits(S, axis=1, bitorder="little")
    ]


def analyze(K, S):
    # A test is a specified support at a specified grade and tariff. Keep
    # a single witness for each dichotomy up to complement.
    mapping = {}
    full = (1 << len(S)) - 1
    for b, col in zip(K, pack(S.T), strict=True):
        if col and col != full:
            mapping.setdefault(min(col, full ^ col), [b, col])
    patterns = np.array(
        [[(v[1] >> j) & 1 for v in mapping.values()] for j in range(len(S))],
        dtype=np.uint8,
    )
    z = info(pack(patterns))
    z["catalogue"] = list(mapping.values())
    assert len(set(pack(S))) == z["levels"][0]
    return z


def describe(roster, old, A):
    report = []
    for i, rate in enumerate(GRADES):
        active = np.flatnonzero((old[:, :, 0] * 100 <= old[:, :, 1] * rate).all(0))
        menus = [roster[j] for j in active]
        a = A[:, :, :, active, :]
        eligible = a[:, :, :, :, 0] * 100 <= a[:, :, :, :, 1] * rate
        rows = []
        for t, H in enumerate(eligible):
            y = H[0]
            key = pack(y)
            report1 = info(key)
            moves = []
            if rate <= 91:
                moves = game(menus, key, menus.index(29486))
            changes = [int(np.count_nonzero(c != y)) for c in H]
            rows.append([report1["levels"], report1["classes"], changes, moves])
        report.append([rate, len(active), rows])
        previous = past(55, "gradechanges")["grades"][i][1]
        assert (
            rows[0][0] == previous["codes"]["levels"]
            and rows[0][1] == previous["codes"]["classes"]
        )
        if rate <= 91:
            assert rows[0][3] == previous["calendar"]
    return report


def groupings(roster, old, A):
    plans = []
    for t, X in enumerate(A):
        for rate in GRADES:
            eligible = (old[:, :, 0] * 100 <= old[:, :, 1] * rate).all(0)
            menus = np.flatnonzero(eligible)
            H = X[0][:, menus]
            observations = H[:, :, 0] * 100 <= H[:, :, 1] * rate
            plans.append((t, rate, [(t, rate, roster[j]) for j in menus], observations))

    def calculate(entries):
        return analyze(
            [key for t, grade, K, q in entries for key in K],
            np.hstack([q for t, grade, K, q in entries]),
        )

    alltests = calculate(plans)
    return {
        "joint": alltests,
        "tariff": [
            calculate([r for r in plans if r[0] == t])["levels"] for t in (0, 1)
        ],
        "grade": [calculate([r for r in plans if r[1] == p])["levels"] for p in GRADES],
        "small": calculate([r for r in plans if r[1] <= 91]),
    }


def online(roster, old, A):
    out = []
    for initial_grade in (90, 91):
        active = np.flatnonzero(
            (old[:, :, 0] * 100 <= old[:, :, 1] * initial_grade).all(0)
        )
        menus = [roster[j] for j in active]
        masks = []
        for rate in GRADES:
            compatible = (old[:, active, 0] * 100 <= old[:, active, 1] * rate).all(0)
            for H in A:
                check = H[:, :, :, 0] * 100 <= H[:, :, :, 1] * rate
                q = check[:, :, active] & compatible[None, None, :]
                assert (q == q[0]).all()
                masks.extend(pack(q[0]))
        z = game(menus, masks, menus.index(29486))
        z.pop("history")
        out.append([initial_grade, len(set(masks)), z])
    return out


def uniform(roster, arr):
    rows = []
    for j, u in enumerate(roster):
        q, k, i = max(
            (Fraction(int(n), int(d)), k, int(i))
            for k, (n, d, i) in enumerate(arr[:, j])
        )
        rows.append((q, u, k, i))
    value = min(v[0] for v in rows)
    return [
        [value.numerator, value.denominator],
        [[u, k, i] for q, u, k, i in rows if q == value],
    ]


def run(times, inputs):
    z = past(55, "gradebook")
    baseline = historical()
    assert controls(baseline) == past(55, "gradechanges")["controls"]
    later = [bind(z), bind(z, True)]
    fixed, conditional = (ledger(x) for x in later)
    roster = options()
    old = price(roster, windows(baseline))
    allfees = np.concatenate([windows(ledger(v, d)) for v in later for d in range(16)])
    A = price(roster, allfees).reshape(2, 16, 16, len(roster), 3)
    known = past(55, "gradechanges")["winners"]
    assert [
        uniform(roster, old),
        *(uniform(roster, np.concatenate([old, X[0]])) for X in A),
    ] == known
    simultaneous = uniform(roster, np.concatenate([old, A[0, 0], A[1, 0]]))
    R, F, G = map(rotations, (baseline, fixed, conditional))
    D = [([j, *key], val) for j, body in enumerate((R, F, G)) for key, val in body]
    dual = solve_game("all", D, True)
    rows = describe(roster, old, A)
    summary = groupings(roster, old, A)
    return {
        "report": rows,
        "questions": summary,
        "arrival": online(roster, old, A),
        "uniform": simultaneous,
        "dual": dual,
    }

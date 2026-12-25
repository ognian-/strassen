"""Score common and longer pilot access. Debit a first service signal or an actual duplication."""

from collections import defaultdict

from ..fiftythree.dates import last
from ..fiftythree.permits import charge, prefix
from ..fortyseven.common import get
from .common import old


def levels(row):
    # Rebuild the thirteen totals at seven horizons independently.
    T = []
    for d in range(6, 19):
        runs = []
        active = True
        debt = pay = weight = 0
        reached = []
        for i, (u, v, x, y, _) in enumerate(row["batches"]):
            if i < 18 and active:
                pay += u + v
                weight += 14 * (u + v)
                debt += u + v
                reached.append(i)
                active = (
                    v < u
                    if not i
                    else 100 * v < 135 * u
                    if i < d
                    else 151 * v < 191 * u
                )
                debt += int(active and v >= u and i < d)
            debt += y if active else x
            if i >= 17:
                runs.append(row["training"] + int(i >= d) + 2 * debt)
        z = sum(runs)
        assert len(runs) == 7 and charge(row, d) == (z, pay)
        T.append([z, pay, weight, reached[-1]])
    return T


def score(rows, held):
    out = defaultdict(list)
    prev = defaultdict(lambda: 15)
    trials = []
    for R, H in zip(rows, held, strict=True):
        B = R["batches"]
        early, i, pay = prefix(B)
        late = last(B)
        T = levels(R)
        V = [k[0] for k in T]
        assert V == H[-1] and pay == min(y[1] for y in T)
        assert T[late - 6][1] == max(y[1] for y in T)
        assert V[late - 6] == min(x[0] for x in T if x[1] == T[late - 6][1])
        oracle = 6 + V.index(min(V))
        event = early == 18
        # First bad continuation. The two chosen schedules to this point
        # pay for the same prefix including the current pilot.
        x, y = B[i][2:4]
        probe = 6 if event and x <= y + 1 else late
        extra = y if probe == 6 and event else x if event else 0
        tests = [
            ("fixed", 15, 0),
            ("six", 6, 0),
            ("header", 18 if B[0][0] == 220 else 6, 0),
            ("first", early, 1),
            ("last", late, 1),
            ("flag", probe, 1 + int(event)),
            ("duplicate", probe, 1 + extra),
            ("informed", oracle, 0),
            ("date_bits", oracle, 4),
        ]
        if event:
            assert T[0][3] == i and late > i
        else:
            assert V[late - 6] == min(V)
        trials.append(
            [
                H[0],
                early,
                i,
                pay,
                late,
                T[late - 6][3],
                T[late - 6][1],
                x if event else None,
                y if event else None,
                probe,
                extra,
                oracle,
            ]
        )
        for name, d, b in tests:
            s = int(d != prev[name])
            prev[name] = d
            cost = V[d - 6] + s + b
            excess = cost - min(V)
            out[name].append([H[0], d, s, b, V[9] - cost, excess])
            if not event and name in ("first", "last", "flag", "duplicate"):
                assert excess <= 3
    return {
        "events": trials,
        "scores": [
            [
                k,
                sum(v[4] for v in L),
                max(v[5] for v in L),
                [v for v in L if v[5] > 3],
                L,
            ]
            for k, L in out.items()
        ],
    }


def run(times, inputs):
    result = []
    for h, rows, held in get("strides", inputs):
        result.append([h, score(rows, held)])
    check = []
    data = old("batches")
    for h, _, _, U in old("permits"):
        R, H = U if U else [data["rows"], data["held"]]
        z = score(R, H)
        V = next(t for t in z["scores"] if t[0] == "last")
        check.append([h, V[2], V[1], [[v[0], v[1], v[5], v[4]] for v in V[4]]])
    assert check == old("dates")["late"]
    return result

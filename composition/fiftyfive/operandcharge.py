"""Close the last two-axis insertion question using a potential on each slice."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfour import _signed as s
from ..fiftyfour.axes import partners
from ..fortyseven.common import past

CENTRE = s.pack([[-5, -7], [-1, -2], [-7, -8]])


def near(x, j):
    if j == 0 or (x ^ CENTRE) & (s.NEG - 1) & ~(127 << (7 * j)):
        return False
    a = s.F[s.factor(x, j) + 81 * (x >> 21)]
    b = s.F[s.factor(CENTRE, j)]
    return tuple(p - q for p, q in zip(b, a, strict=True)) in s.FI


def charges(word):
    rows = []
    for (x, y, u), w in s.ledger(word).items():
        j = s.axis(x, y, u)
        n = near(x, j) + near(y, j)
        if n:
            rows.append([x, y, u, j, w, n, w * n])
    return rows


def payload(params, base):
    live, protected, T = params
    d, n, *loan = base[0]
    assert (d, n) == (1, 2)
    rows = [[len(v), *v] for v in (live, protected)]
    rows.extend([[d, *loan], *T, *s.F, [CENTRE]])
    slots = s.history(*params, base)["slots"]
    for r in range(3):
        for i, (k, h, debts) in enumerate(slots[1:], 1):
            a, b = (
                [x for x in v if s.factor(x, r) == s.factor(CENTRE, r)]
                for v in (h, debts)
            )
            assert len(a) + len(b) <= 5 and 1 <= k < 16
            rows.append([i, r, k, len(a), len(b), *a, *b])
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def changed(params, full, marks):
    """Keep the original base and all dates. Remove disjoint planar intervals."""
    slots = s.history(*params, full)["slots"]
    deleted = []
    costs = []
    for h, stop in marks.items():
        best = {h: (0, [])}
        for i in range(h, stop):
            count, path = best[i]
            if i + 1 not in best or best[i + 1][0] > count + 1:
                best[i + 1] = (count + 1, path)
            axes = set()
            for j in range(i + 1, stop + 1):
                axes.add(s.axis(*s.label(*full[j - 1][1:])))
                if len(axes) > 2:
                    break
                if slots[i] == slots[j] and (j not in best or best[j][0] > count):
                    best[j] = (count, path + [(i, j)])
        n, removed = best[stop]
        deleted.extend(removed)
        costs.append([h, (stop - h) // 2, n // 2])
    hidden = {v for i, j in deleted for v in range(i, j)}
    base = [v for i, v in enumerate(full) if i not in hidden]
    proof = s.history(*params, full, dict(deleted))
    assert all(len(axes) <= 2 for _, _, _, axes in proof["records"])
    assert proof["slots"] == s.history(*params, base)["slots"]
    assert s.ledger(base) and not s.ledger(full)
    return {
        "retained": costs,
        "erased": deleted,
        "joins": len(base) // 2,
        "residual": s.balances(s.ledger(base)),
        "charge": sum(q[-1] for q in charges(base)),
    }


def run(times, inputs):
    results = past(54, "stock")
    previous = past(54, "axes")
    entry = results["inputs"]
    params = s.from_inputs(entry, 506)
    words = s.source()
    base = words[506]
    data = json.loads(s.FILE.read_text())
    assert partners(entry, base) == previous["operand506"]
    assert previous["excluded"] == 18
    amount = charges(base)
    assert sum(q[-1] for q in amount) == 1
    with TemporaryDirectory() as tmp:
        binary = str(Path(tmp) / "closure")
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                str(Path(__file__).with_name("_operandcharge.cpp")),
                "-o",
                binary,
            ]
        )
        lines = check_output(
            [binary], text=True, input=payload(params, base)
        ).splitlines()
    rows = [list(map(int, row.split())) for row in lines]
    counts = [len(rows), *[sum(q[i] for q in rows) for i in range(3, 6)]]
    assert counts == [43, 9915920, 40325570, 349976]
    sizes = {}
    for key, loops in data["circuits"].items():
        i = int(key)
        P = s.from_inputs(entry, i)
        T = P[-1]
        size = 25
        for n, *_ in T:
            size += 3 - 2 * n
            assert size <= 31
        W, marks = s.insert(words[i], loops, data["pairs"])
        assert not s.ledger(W) and s.history(*P, W, marks)["peak"] == 31
        sizes[key] = len(W) // 2
        if key == "506":
            alt = changed(P, W, marks)
        if key in data["planar"]:
            W, marks = s.insert(words[i], data["planar"][key], data["pairs"])
            assert not s.ledger(W)
            assert all(len(q[-1]) <= 2 for q in s.history(*P, W, marks)["records"])
    assert len(sizes) == 21 and set(data["planar"]) == {"540", "541"}
    return {
        "centre": CENTRE,
        "weights": amount,
        "roots": 3 * (len(base) - 1),
        "counts": counts,
        "components": rows,
        "changed_base": alt,
        "three_axis_joins": sizes,
        "requires_three": previous["excluded"] + 1,
        "two_possible": sorted(data["planar"]),
    }

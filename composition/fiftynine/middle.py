"""One-loss integer panels of the middle incidence kernel."""

import json
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path
from subprocess import check_output
from subprocess import run as compile_file
from tempfile import TemporaryDirectory

I = (0, 1, 2, 3, 5, 6, 7, 9, 15, 16, 21, 23, 27, 29)
N = 14
REQUIRES = ("binboth",)


@lru_cache(None)
def diagrams(n):
    if n == 0:
        return ((),)
    return tuple(
        ((0, 2 * i + 1),)
        + tuple((a + 1, b + 1) for a, b in u)
        + tuple((a + 2 * i + 2, b + 2 * i + 2) for a, b in v)
        for i in range(n)
        for u in diagrams(i)
        for v in diagrams(n - 1 - i)
    )


def coords():
    keys = [frozenset(s) for s in combinations(range(8), 4) if not s[0]]
    C = [
        [
            (-1) ** sum(b in s for a, b in p)
            if all((a in s) != (b in s) for a, b in p)
            else 0
            for p in diagrams(4)
        ]
        for s in keys
    ]
    return keys, C


def inverse(C, selected):
    """Fraction-free right reduction of C by a selected minor."""
    rows = [[*C[i]] for i in selected] + [r[:] for r in C]
    m = len(selected)
    prev = 1
    for j in range(m):
        k = next((k for k in range(j, m) if rows[j][k]), None)
        if k is None:
            return 0, None
        if k != j:
            for row in rows:
                row[j], row[k] = row[k], -row[j]
        a = rows[j]
        p = a[j]
        for i, b in enumerate(rows):
            if i != j:
                rows[i] = [
                    b[j] if l == j else (p * x - b[j] * y) // prev
                    for l, (x, y) in enumerate(zip(b, a))
                ]
        rows[j] = [prev if l == j else -v for l, v in enumerate(a)]
        prev = p
    r = rows[m:]
    assert all(
        r[j] == [prev * int(i == k) for k in range(m)] for i, j in enumerate(selected)
    )
    return abs(prev), r if prev > 0 else [[-v for v in row] for row in r]


def problem():
    keys, C = coords()
    slots = [sum((a % 2) << i for i, a in enumerate(row)) for row in C]
    known = {}
    basis = {}
    for i, x in enumerate(slots):
        y = 1 << i
        while x:
            t = x.bit_length()
            if t not in known:
                known[t] = x, y
                break
            x ^= known[t][0]
            y ^= known[t][1]
        else:
            basis[i] = y
    assert len(basis) == 21
    rows = slots[:]
    for j in range(7):
        for k in keys:
            s = (k ^ {j, j + 1}) if (j in k) != (j + 1 in k) else k
            rows.append(keys.index(s if 0 in s else set(range(8)) - s))
    d, M = inverse(C, I)
    assert d == 2
    new = sorted(set(range(35)) - set(I))
    for (b, z), i in zip(basis.items(), new):
        rows.extend([b, z, *M[i]])
    return (" ".join(map(str, rows)) + "\n").encode()


def panel():
    with TemporaryDirectory() as dest:
        exe = Path(dest) / "middle"
        compile_file(
            ["cc", "-O1", str(Path(__file__).with_name("_middle.c")), "-o", str(exe)],
            check=True,
        )
        result = check_output([str(exe)], input=problem()).decode()
    return result


def circuit(data):
    C = coords()[1]
    result = []
    changes = []
    totals = []
    for line in data.splitlines():
        which, *rest = line.split()
        record = list(map(int, rest))
        if which == "count":
            totals = record
        elif which == "hist":
            changes.append(record)
        elif which == "minor":
            n, *slots = record
            other = sorted(set(range(35)) - set(I))
            chosen = [i for k, i in enumerate(I) if k not in slots[:4]] + [
                other[v] for v in slots[4:]
            ]
            d, Y = inverse(C, chosen)
            assert d == n
        else:
            assert which == "orbit"
            mask, qty = record
            P = [i for i in range(35) if mask >> i & 1]
            bills = []
            for j in P:
                A = [i for i in P if i != j]
                d, Y = inverse(C, A)
                assert d % 2 == 1
                heights = [max(map(abs, col)) for col in zip(*Y)]
                masses = [sum(map(abs, col)) for col in zip(*Y)]
                # The two complementary coordinates per paid output
                # of the signed kernel give the same total after restoration.
                for k, row in enumerate(Y):
                    assert all(
                        sum(x * C[i][t] for x, i in zip(row, A)) == d * z
                        for t, z in enumerate(C[k])
                    )
                bills.append(
                    [j, d, max(heights), sum(masses), max(masses), 70 + max(masses)]
                )
            result.append(
                {
                    "selected": P,
                    "count": qty,
                    "losses": bills,
                    "worst": [max(x) for x in list(zip(*bills))[1:]],
                }
            )
    assert sum(a["count"] for a in result) == totals[1]
    assert sum(k for v, k in changes) == comb(14, 4) * comb(21, 4)
    return {"binary": totals, "orbits": result, "four": changes}


def replacements(inputs):
    # First two entrants. Take the old slots only.
    old = json.loads((Path(inputs) / "binboth.json").read_text())
    out = []
    for b in old:
        z, a, c, d = b["sizes"]
        sizes = [a - 1, c - 1, d]
        n = b["n"]
        assert sum(sizes) + z == n
        failures = sum(comb(z + t, 4) for t in sizes) - 2 * comb(z, 4)
        out.append(
            {
                "n": n,
                "sizes": [z, *sizes],
                "total": comb(n, 4),
                "drops": failures,
                "exchanges": failures * comb(b["spares"], 2),
            }
        )
    return out


def cm():
    # Coordinates ordered +,-,+,-. The signs in a winding matter modulo four.
    legs = [1, -1, 1, -1]
    good = []
    for x in range(16):
        if sum(s for i, s in enumerate(legs) if x >> i & 1) == 0:
            good.append(x)
    rows = []
    for z in range(1, 16):
        if z.bit_count() != 2:
            continue
        fixed = [x for x in good if (x & z).bit_count() % 2 == 0]
        r = 2 if z not in (3, 12) else 1
        moves = any((x & 3).bit_count() % 2 for x in fixed)
        rows.append([z, fixed, r, 16 if moves else 32])
    return rows


def run(times=None, inputs=None):
    if inputs is None:
        inputs = Path(__file__).resolve().parents[2] / "artifacts/campaign59"
    return {"kernel": circuit(panel()), "physical": replacements(inputs), "cm": cm()}

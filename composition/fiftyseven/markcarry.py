"""Simultaneous raw switches, periodic obstructions and exact schedules."""

from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from .omissions import root


def v(w):
    return ((w - 1) & (1 - w)).bit_length() - 1 if w != 1 else 100


def projected(k, h):
    """Menu at precision h on the low h columns of any length k>=h."""
    assert k >= h
    a = root(h)
    rows = []
    for i in range(h):
        m = 1 << (h - i)
        vals = {
            sign * (pow(a, k - i, m) - (pow(a, k - i - r, m) << r)) % m
            for sign in (-1, 1)
            for r in range(1, h - i + 1)
        }
        rows.append(sorted(vals, key=lambda w: (-v(w), w)))
    return rows


def gap(k):
    return min(
        [6, k - 1] + [i + v(row[0]) for i, row in enumerate(projected(k, min(6, k)))]
    )


def build(h):
    exe = Path(h) / "carry"
    check_call(
        [
            "g++",
            "-std=c++17",
            "-Wall",
            "-Wextra",
            "-O3",
            "-march=native",
            Path(__file__).with_name("_markcarry.cpp"),
            "-o",
            exe,
        ]
    )
    return exe


def specification(k, d, H, sides, cap):
    rows = projected(k, H + 1)
    return f"{H + 1} {d} {sides} {H} {cap}\n" + "".join(
        " ".join(map(str, [len(v), *v])) + "\n" for v in rows
    )


def test(exe, jobs):
    q = "".join(specification(*j) for j in jobs)
    lines = check_output([exe], text=True, input=q).splitlines()
    result = []
    for (k, d, H, s, cap), line in zip(jobs, lines, strict=True):
        u, t, y, j, cost, stopped, *tally = map(int, line.split())
        assert (u, t, y, j) == (H + 1, d, s, H) and cost <= cap
        n = H - d + 1
        counts = list(zip(tally[: 2 * n : 2], tally[1 : 2 * n : 2], strict=True))
        assert sum(a << (i + d - 1) for i, (a, b) in enumerate(counts)) == cost
        witness = [x >> i for i, x in enumerate(tally[2 * n :])]
        if witness:
            assert not stopped and all(
                x in r for x, r in zip(witness, projected(k, H + 1), strict=True)
            )
        result.append([k, d, H, s, cap, cost, stopped, counts, witness])
    return result


def replay(row):
    from ..fiftysix import switchdegree as sd

    k, d, H, s, _cap, _cost, stopped, _, w = row
    assert H + 1 == k and w and s == 3 and not stopped
    u = sd.trace(1, 2, k)
    choices = [sd.options(k - i, u)[x] for i, x in enumerate(w)]
    out = sd.ordinary(w)
    assert max(out) <= k - d
    return [k, out, choices, w]


def run(times, inputs):
    # Precision h=11. Include both separate objectives, and one shared choice.
    cyl = [(k, 6, 11, s, 9000000) for k in range(20, 532, 16) for s in (1, 2, 3)]
    with TemporaryDirectory() as h:
        exe = build(h)
        cases = test(exe, cyl)
        assert not any(t[6] for t in cases)
        missing = [
            [
                k % 512
                for k, d, H, side, _, _, _, _, out in cases
                if not out and side == s
            ]
            for s in (1, 2, 3)
        ]
        assert all(
            set(m) == {k for k in range(512) if k % 128 in (4, 20, 36, 84, 100)}
            for m in missing
        )
        # Through h=13 the two cheapest lifted classes on each branch.
        deeper = test(
            exe,
            [
                (k, 6, 13, 3, 20000000)
                for k in range(20, 532, 16)
                if k % 128 in (52, 68, 116)
            ],
        )
        previous = test(
            exe,
            [(k, gap(k), k - 1, 3, 100000000) for k in range(5, 16)]
            + [(17, 3, 16, 3, 100000000)],
        )
        confirmed = [replay(q) for q in previous]
        saved = {
            18: [
                221361,
                126233,
                2905,
                16177,
                5241,
                7531,
                2547,
                1715,
                761,
                263,
                17,
                59,
                17,
                27,
                3,
                5,
                3,
                1,
            ],
            19: [
                430401,
                114345,
                36781,
                59869,
                16591,
                9073,
                3805,
                1549,
                469,
                609,
                263,
                129,
                17,
                53,
                13,
                13,
                1,
                3,
                1,
            ],
            20: [
                864017,
                430401,
                148901,
                70445,
                29449,
                30037,
                2143,
                3465,
                1993,
                1569,
                517,
                263,
                33,
                125,
                63,
                13,
                3,
                5,
                1,
                1,
            ],
        }
        for k, w in saved.items():
            confirmed.append(replay([k, 4, k - 1, 3, 0, 0, False, [], w]))
    return {
        "gaps": [gap(k) for k in range(1, 49)],
        "near": cases,
        "later": deeper,
        "witness": confirmed,
    }

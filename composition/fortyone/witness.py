"""Price a third measurement only on disagreement and compare across caps."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..thirty.common import old
from ..twentynine.signed import m
from ..thirtythree.common import get


def run(times, inputs, pareto=3):
    _, trials = m.prepare()
    refs = iter(get("sensors")["damaged"])
    text = []
    tests = []
    for trial, report in zip(trials, old("signed")["reports"], strict=True):
        states, bit, goals = trial[3]
        rows = [(p, s, h) for p, _, rs in report["faults"] for s, h, *_ in rs]
        text.append([len(states), len(goals), 2 * bit, len(rows)])
        text.append(states)
        text.append(
            [
                sum(1 << j for j, g in enumerate(goals) if g >> i & 1)
                for i in range(len(states))
            ]
        )
        for p, s, h in rows:
            ref = next(refs)
            assert [p, s] == ref[:2]
            text.append([p, s, ref[5][0]])
            tests.append((states, p, s, ref))
    assert next(refs, None) is None
    with TemporaryDirectory() as d:
        exe = Path(d) / "counts"
        # A flagged second reply consumes the sole fault. The first
        # reply is now clean, so the exact survivor set is h.
        src = (Path(__file__).parents[1] / "thirtythree/counts.cpp").read_text()
        src = src.replace(
            "if (moves.size() != p[u].size())",
            """int flag=price(Row{},cap,budget);
          if(flag<0)continue;
          for(int i=0;i<3;i++)expected+=popcount(h[i])*(bits+max(1,popcount(unsigned(flag))));
          if (moves.size() != p[u].size())""",
        ).replace(
            'for(int q:moves)cout<<q<<" ";',
            'for(int q:moves)cout<<q<<" ";cout<<flag<<" ";',
        )
        source = Path(d) / "flag.cpp"
        source.write_text(src)
        check_output(
            [
                "g++",
                "-O3",
                *(["-DPARETO"] if pareto else []),
                *(["-DEXPECT"] if pareto in (2, 3) else []),
                *(["-DMIXTURE"] if pareto == 3 else []),
                "-std=c++20",
                "-DENVELOPE",
                "-DDISAGREE",
                source,
                "-o",
                exe,
            ]
        )
        lines = check_output(
            [exe], text=True, input="\n".join(" ".join(map(str, row)) for row in text)
        ).splitlines()
    out = []
    for (states, p, s, ref), line in zip(tests, lines, strict=True):
        from fractions import Fraction as F

        row = list(map(int, line.split()))
        i = 3

        row0 = row[0]
        variants = {}
        h = sum((p & v).bit_count() == s for v in states)
        while i < len(row):
            cap, a, b, u = row[i : i + 4]
            k = i + 6 + u.bit_count()
            plan = row[i + 3 : k]
            c = h * (u.bit_count() + max(1, plan[-1].bit_count()))
            key = cap, b - c, c
            if key not in variants or a < variants[key][0]:
                variants[key] = (a, plan)
            i = k
        assert i == len(row)
        cells = []
        for fee in (0, 1, 2, 4, 8, 16, 32, 64):
            data = sorted(
                (a + fee * k, b, c, k, plan)
                for (k, b, c), (a, plan) in variants.items()
            )
            front = []
            for row in data:
                if not any(all(s <= t for s, t in zip(u[:3], row[:3])) for u in front):
                    front.append(row)
            active = []
            corners = {(F(i), F(j)) for i in [0, 1] for j in [0, 1]}
            for row in front:
                a, b, c, k, plan = row
                poly = [(F(0), F(0)), (F(1), F(0)), (F(1), F(1)), (F(0), F(1))]
                for d, e, f, *_ in front:
                    if not poly:
                        break
                    outpoly = []

                    def val(pt):
                        return a - d + (b - e) * pt[0] + (c - f) * pt[1]

                    for i, Q in enumerate(poly):
                        P = poly[i - 1]
                        u, v = val(P), val(Q)
                        if u * v < 0:
                            outpoly.append(
                                tuple(x + (y - x) * u / (u - v) for x, y in zip(P, Q))
                            )
                        if v <= 0:
                            outpoly.append(Q)
                    poly = outpoly
                if poly:
                    area = (
                        sum(
                            poly[i - 1][0] * v - poly[i - 1][1] * u
                            for i, (u, v) in enumerate(poly)
                        )
                        / 2
                    )
                    assert area >= 0
                    for u, v in poly:
                        assert a + b * u + c * v == min(
                            d + e * u + f * v for d, e, f, *_ in data
                        )
                    active.append(
                        [
                            row,
                            [[str(x), str(y)] for x, y in poly],
                            str(area),
                            bool(set(poly) & corners),
                        ]
                    )
            assert sum(F(x[2]) for x in active) == 1
            cells.append([fee, len(front), active])
        out.append([p, s, row0, len(variants), cells])
    return out

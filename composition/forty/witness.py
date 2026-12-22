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
        # Exact lower envelope in the flag weight, separately for
        # each fixed price and substitution weight.
        changes = []
        for fee in (0, 1, 2, 4, 8, 16, 32, 64):
            slices = []
            for sub in (0, F(1, 8), F(1, 2), 1):
                best = {}
                for (cap, b, c), (a, plan) in variants.items():
                    z = (a + fee * cap + sub * b, cap, a, b, plan)
                    best[c] = min(best.get(c, z), z)
                env = []
                for c, (x, k, a, b, plan) in sorted(best.items(), reverse=True):
                    lo = max(
                        [F(0)]
                        + [F(x - y, d - c) for d, (y, *_) in best.items() if d > c]
                    )
                    hi = min(
                        [F(1)]
                        + [F(y - x, c - d) for d, (y, *_) in best.items() if d < c]
                    )
                    if lo <= hi:
                        env.append([str(lo), str(hi), k, a, b, c, plan])
                slices.append([str(sub), env])
            changes.append([fee, slices])
        out.append([p, s, row[0], len(variants), changes])
    return out

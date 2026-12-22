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
        caps = {}
        while i < len(row):
            cap, a, b, u = row[i : i + 4]
            k = i + 6 + u.bit_count()
            t = caps.setdefault(cap, {})
            if b not in t or a < t[b][0]:
                t[b] = [a, u, *row[i + 4 : k]]
            i = k
        assert i == len(row)
        front = []
        for cap, Q in sorted(caps.items()):
            for b, (a, *plan) in sorted(Q.items()):
                lo = max(
                    [F(0)]
                    + [F(2 * (a - c), d - b) for d, (c, *_) in Q.items() if d > b]
                )
                hi = min(
                    [F(2)]
                    + [F(2 * (c - a), b - d) for d, (c, *_) in Q.items() if d < b]
                )
                if lo <= hi:
                    front.append([cap, str(lo), str(hi), a, b, plan])
        # A line at a higher cap is dominated when a lower one costs
        # no more. Intersect the strict half-lines, preserving endpoints.
        keep = []
        for cap, start, h, a, b, plan in front:
            lo, hi = F(start), F(h)
            others = [(c, d) for k, _, _, c, d, _ in front if k < cap]
            for c, d in others:
                if d > b:
                    lo = max(lo, F(2 * (a - c), d - b))
                if d < b:
                    hi = min(hi, F(2 * (c - a), b - d))
                if d == b and c <= a:
                    hi = -1

            def feasible(w):
                return all(2 * a + w * b < 2 * c + w * d for c, d in others)

            if lo <= hi and feasible((lo + hi) / 2):
                keep.append(
                    [cap, str(lo), str(hi), feasible(lo), feasible(hi), a, b, plan]
                )
        out.append([p, s, row[0], front, keep])
    return out

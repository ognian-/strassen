"""Restore feasible forms before enforcing replacement width."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..thirty.common import old
from ..thirtythree.common import get
from ..twentynine.signed import m


def run(times, inputs):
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
                "-DPARETO",
                "-DEXPECT",
                "-DMIXTURE",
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
    tests_here = []
    out = []
    for (states, p, s, ref), line in zip(tests, lines, strict=True):
        row = list(map(int, line.split()))
        i = 3

        variants = {}
        h = sum((p & v).bit_count() == s for v in states)
        while i < len(row):
            cap, a, b, u = row[i : i + 4]
            k = i + 6 + u.bit_count()
            plan = row[i + 3 : k]
            c = h * (u.bit_count() + max(1, plan[-1].bit_count()))
            key = cap, b - c, c, h * max(1, plan[-1].bit_count())
            if key not in variants or a < variants[key][0]:
                variants[key] = (a, plan)
            i = k
        assert i == len(row)

        # Third coordinate scales the capacity fee from zero to 64.
        forms = {}
        for (k, b, c, e), (a, plan) in variants.items():
            forms.setdefault((a, b, c - e, 64 * k, e), plan)
        from ..fortyfour.witness import interval
        from .common import past

        # Unpruned forms. The marked plan may be unavailable.
        for j, r, reference in past(43, "witness")["edges"]:
            if j != len(out):
                continue
            records = []
            for cap in range(
                1, 1 + max(max(1, t[-1].bit_count()) for t in forms.values())
            ):
                G = {f: t for f, t in forms.items() if max(1, t[-1].bit_count()) <= cap}
                records.append(
                    [
                        cap,
                        len(G),
                        [
                            interval(G, tuple(r), e, 0) if tuple(r) in G else None
                            for e in (0, 1)
                        ],
                    ]
                )
            assert records[-1][-1] == reference
            tests_here.append([j, r, records])
        out.append(len(forms))
    return dict(counts=out, edges=tests_here)

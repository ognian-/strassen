"""Clip the winner regions on a four-dimensional price cube."""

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
            key = cap, b - c, c, h * max(1, plan[-1].bit_count())
            if key not in variants or a < variants[key][0]:
                variants[key] = (a, plan)
            i = k
        assert i == len(row)

        # Third coordinate scales the capacity fee from zero to 64.
        forms = {}
        for (k, b, c, e), (a, plan) in variants.items():
            forms.setdefault((a, b, c - e, 64 * k, e), plan)
        front = []
        for r in sorted(forms):
            if not any(all(x <= y for x, y in zip(u, r)) for u in front):
                front.append(r)
        from itertools import product

        corners = list(product((F(0), F(1)), repeat=4))
        cells = []
        for r in front:
            # Active supporting planes at each vertex. Along an edge the
            # two endpoints share at least three active constraints.
            P = {x: {2 * j + int(v) for j, v in enumerate(x)} for x in corners}
            for h, q in enumerate(front, 8):
                if q == r or not P:
                    continue
                a, b, c, d, e = [x - y for x, y in zip(r, q)]
                L = {p: a + b * p[0] + c * p[1] + d * p[2] + e * p[3] for p in P}
                Q = {
                    p: H | ({h} if not L[p] else set())
                    for p, H in P.items()
                    if L[p] <= 0
                }
                for p, u in L.items():
                    if u >= 0:
                        continue
                    for y, v in L.items():
                        H = P[p] & P[y]
                        if v <= 0 or len(H) < 3:
                            continue
                        x = tuple((s * v - t * u) / (v - u) for s, t in zip(p, y))
                        Q.setdefault(x, set()).update(H | {h})
                P = Q
            if not P:
                continue

            def price(q, p):
                return q[0] + sum(x * y for x, y in zip(q[1:], p))

            for p in P:
                assert price(r, p) == min(price(q, p) for q in front)
            pivot = {}
            for p in P:
                v = [x - y for x, y in zip(p, next(iter(P)))]
                for j, u in pivot.items():
                    v = [x - y * v[j] / u[j] for x, y in zip(v, u)]
                if any(v):
                    pivot[next(i for i, x in enumerate(v) if x)] = v
            cells.append(
                [
                    r,
                    forms[r],
                    len(pivot),
                    bool(set(corners) & P.keys()),
                    any(v in (0, 1) for p in P for v in p),
                    [list(map(str, p)) for p in sorted(P)],
                ]
            )
        out.append([row0, len(forms), len(front), cells])
    from .common import get as control

    faces = []
    for j, (_, _, _, cells) in enumerate(control("witness")):
        for r, _, rank, corner, touched, P in cells:
            if rank == 3 and not corner:
                faces.append(
                    [
                        j,
                        r,
                        [
                            [i, a, sum(F(x[i]) == a for x in P)]
                            for i in range(3)
                            for a in range(2)
                            if any(F(x[i]) == a for x in P)
                        ],
                    ]
                )
    edges = []
    for j, (_, _, _, cells) in enumerate(out):
        for r, _, rank, corner, touched, P in cells:
            if rank != 4 or corner:
                continue
            intervals = []
            for e in [0, 1]:
                p = [F(x) for x, y, z, t in P if (F(y), F(z), F(t)) == (0, 1, e)]
                assert p
                intervals.append([str(min(p)), str(max(p))])
            edges.append([j, r, intervals])
    return dict(faces=faces, panels=out, edges=edges)

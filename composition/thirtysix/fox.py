from ..thirtythree.net import forms, mixed, extra, f
from ..thirtyfour.fox import witness, split
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from .common import get
from math import comb


def run(times, inputs):
    panel = get("fox")
    failures = [set(map(tuple, g)) for g, *_ in panel["repairs"]]
    proofs = [witness()[-1], split(0, 1)[-1], split(1, 3)[-1]]
    from .common import past

    candidates = sorted(
        {
            (a, b, s)
            for group in past(32, "net")["supports"]
            for a, b, _ in group
            for s in [-1, 1]
        }
    )

    def bank(S):
        return f.bank() + extra(sorted(S))

    def fail(H):
        for i, S in enumerate(failures):
            q = bank(S | set(H))
            for j, v in enumerate(proofs):
                affected = [k for k, t in enumerate(q) if f.x.x.dot(t, v)]
                if len(affected) < 5:
                    return [i, j, affected]

    p = 1000003
    maps = [a + b + c for (a, b), c in zip(forms(p), mixed(p))]
    out = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "check"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-fopenmp",
                Path(__file__).with_name("repair.cpp"),
                "-o",
                exe,
            ]
        )
        for r in (1,):
            trials = []
            for H in combinations(candidates, r):
                bad = fail(H)
                if bad:
                    trials.append([H, bad])
                    continue
                banks = [bank(S | set(H)) for S in failures]
                assert len(set(map(len, banks))) == 1
                width = len(banks[0])
                raw = (
                    f"{len(banks)}\n"
                    + "\n".join(
                        " ".join(str(t % p) for t in v) for m in maps for v in m
                    )
                    + f"\n{width}\n"
                    + "\n".join(
                        " ".join(str(t % p) for t in v) for m in banks for v in m
                    )
                )
                rows = check_output([exe], input=raw, text=True).splitlines()
                trials.append(
                    [
                        H,
                        None,
                        comb(width, 4) * len(banks),
                        [list(map(int, t.split()))[:5] for t in rows],
                    ]
                )
            out.append(trials)
            if any(not t[1] and not t[3] for t in trials):
                break
            if r == 1 and any(not t[1] and t[3] for t in trials):
                break
    return out

"""A single extra seal forcing the tenth edit at row 245."""

from ..fortyfive.dispatch import run as solve
from .common import past


def run(times, inputs):
    base = past(41, "dispatch")[1][-1][-2][1][1]
    add = past(47, "dispatch")[0][-1][1]
    out = []
    for tags, n, _, _ in past(48, "dispatch"):
        if n != 10:
            continue
        frozen = [
            next(t for t in (base if k != 16 else add) if t[0] == k) for k in tags
        ]

        seals = []

        def record(solver, L, seals=seals):
            seals.extend(L.values())

        def trial(drop, frozen=frozen, **kwargs):
            return bool(
                solve(
                    times,
                    inputs,
                    deviation=set(),
                    installs=frozen,
                    edits=9,
                    seal_prefix=246,
                    skip_seals=drop,
                    **kwargs,
                )
            )

        assert not trial(set(), diagnose=record)
        core = (4, 245, 0)
        assert core in seals

        def drop(d, seals=seals, core=core):
            return {k for k in seals if k != core and k[1] >= d}

        lo, hi = 0, 245
        assert trial(drop(0)) and not trial(drop(245))
        log = []
        while hi - lo > 1:
            m = (lo + hi) // 2
            z = trial(drop(m))
            log.append([m, z])
            if z:
                lo = m
            else:
                hi = m
        cut = sorted(drop(lo) - drop(hi))
        witnesses = [[x, trial(drop(lo) - {x})] for x in cut]
        out.append([tags, hi, log, witnesses, trial(drop(hi) | {core})])
    return out

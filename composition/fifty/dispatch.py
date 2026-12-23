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
        from itertools import combinations

        seals = []

        def record(solver, L, *, seals=seals):
            seals.extend(q for q in L.values() if q[1] == 245)

        def trial(*, frozen=frozen, **kwargs):
            return solve(
                times,
                inputs,
                deviation=set(),
                installs=frozen,
                edits=9,
                seal_prefix=246,
                **kwargs,
            )

        assert not trial(diagnose=record)
        seals = sorted(set(seals))
        log = []
        for n in range(len(seals) + 1):
            for P in combinations(seals, n):
                z = trial(skip_seals=set(seals) - set(P))
                log.append([P, bool(z)])
                if not z:
                    break
            else:
                continue
            break
        out.append([tags, seals, log])
    return out

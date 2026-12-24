"""How much earlier history must be sealed before the two late seals are decisive?"""

from ..fortyfive.dispatch import run as solve
from .common import old, past


def run(times, inputs):
    base = past(41, "dispatch")[1][-1][-2][1][1]
    add = past(47, "dispatch")[0][-1][1]
    literal = {v[1]: v for v in past(32, "fold")["literal"]}
    core = {(4, 245, 0), (4, 244, 1)}
    log = []
    for tags, *_ in old("dispatch"):
        for change in [None, *tags]:
            installs = []
            for tag in tags:
                row = next(
                    q
                    for q in (add if (tag == 16) ^ (change == tag) else base)
                    if q[0] == tag
                )
                k, parts, h = row
                if k == 16 and change == k:
                    # Only one split is installed on 16. Keep the other source
                    # of the two from the earlier two-split recipe.
                    parts = [next(p for p in parts if p != 319)]
                    h = [(i, j) for i, j in h if literal[k][4][i][j] in parts]
                installs.append([k, parts, [list(x) for x in h]])
            seals = set()

            def record(solver, L, seals=seals):
                seals.update(L.values())

            solve(
                times,
                inputs,
                installs=installs,
                deviation=set(),
                seal_prefix=246,
                diagnose=record,
            )
            assert core <= seals

            def trial(cut, keep=core, seals=seals, installs=installs):
                return solve(
                    times,
                    inputs,
                    installs=installs,
                    deviation=set(),
                    edits=9,
                    seal_prefix=246,
                    skip_seals={s for s in seals if s[1] >= cut and s not in keep},
                )

            lo, hi = -1, 245
            history = []
            while hi - lo > 1:
                mid = (lo + hi) // 2
                good = bool(trial(mid))
                history.append([mid, good])
                if good:
                    lo = mid
                else:
                    hi = mid
            winner = trial(lo) if lo >= 0 else None
            if winner:
                assert winner[0] == 1010
            singles = (
                [[v, bool(trial(hi, {v}))] for v in sorted(core)] if hi <= 244 else []
            )
            log.append(
                [
                    tags,
                    change,
                    installs,
                    len(seals),
                    hi if hi <= 244 else None,
                    history,
                    singles,
                    winner,
                ]
            )
    return log

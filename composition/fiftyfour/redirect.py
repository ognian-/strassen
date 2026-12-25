"""Two simultaneous moves can transfer the missing origin."""

import json

from ..fiftythree.holes import walker
from ..fortyeight.fold import replay
from ..fortyfive.common import get
from .common import old, past
from .fibrecost import collect


def minima(H, origins, C):
    # Every hitting set must hit the first conflict. Repeat after deletion.
    walk = walker(H, C)
    A = walk(origins)
    assert A
    winners = set()
    attempts = []
    for e in A[-1]:
        B = walk(origins, {e})
        assert B
        attempts.append([e, B])
        for f in B[-1]:
            if not walk(origins, {e, f}):
                winners.add(tuple(sorted((e, f))))
    out = []
    for e, f in sorted(winners):
        r = collect(H, origins, C, {e, f})
        assert r[:2] == ([], 0)
        out.append([e, f, r])
    assert out
    return [A, attempts, out]


def run(times, inputs):
    C = past(24, "dispatch")["cells"]
    safe = json.loads((inputs / "fibrecost.json").read_text())["safe"]
    sig = get("menus")["fold"][1]
    V = past(41, "fold")["changed"]
    it = iter(old("holes"))

    def case(a, b, choice, H, S, bad):
        Z = next(it)
        target = Z["core"][1][0]
        assert list(choice) == [a, a] and V[b] == target
        assert S[0] == S[1]
        orig = list(enumerate(S[0]))
        assert collect(H, orig, C)[0] == [t for t, G in bad]
        fixed = minima(H, orig, C)
        changed = S[0].copy()
        changed[target] = 0
        cut = collect(H, enumerate(changed), C, {(0, 1)})
        assert cut[:2] == ([], 0)
        trials = []
        for drop in safe:
            rows = [row[:] for row in H]
            start = S[0].copy()
            spare = start[drop]
            mods = []
            if drop != target:
                start[target] = spare
                for j, y in zip((1, 8), sig[b]):
                    mods.append([spare, j, rows[spare][j], y])
                    rows[spare][j] = y
                assert all(u != v for h, j, u, v in mods)
            K = [(x, t) for x, t in enumerate(start) if x != drop]
            full = collect(rows, K, C)
            assert full[:2] == ([], 0)
            two = None
            if drop != target:
                two = collect(rows, [(0, start[0]), (target, start[target])], C)
                assert not two[0]
                for h, j, u, v in mods:
                    rows[h][j] = u
                    assert walker(rows, C, 5)([(0, start[0]), (target, start[target])])
                    rows[h][j] = v
            trials.append([drop, spare, int(start != S[0]), mods, full, two])
        # Fresh host with the missing signature. Reuse an old row for the seven
        # letters unreachable at this new start.
        extra = H[0].copy()
        extra[1], extra[8] = sig[b]
        changed[target] = len(H)
        all_origins = collect(H + [extra], enumerate(changed), C)
        assert all_origins[:2] == ([], 0)
        return {
            "case": Z["case"],
            "merged": [V[a], target],
            "fixed": fixed,
            "free": cut,
            "drop": trials,
            "extra": [extra, all_origins],
        }

    return replay(times, inputs, case)["feasible"]

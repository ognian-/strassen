"""Four independent raw roots and one completely live replay."""

from pathlib import Path

from ..nineteen import walsh as a


def replay(lib):
    x = a.x
    i = min(range(len(lib)), key=lambda i: len(lib[i].p.ops))
    arm = lib[i]
    best = x.compose(lib, [(i, 255, 255)] * 2, (i, i))
    q = x.Program(16)
    # Four direct roots supply the first two crossings of each sign.
    direct = {(s, j): q.add(j + 1, s * (j + 9)) for j in range(2) for s in (1, -1)}
    out = []
    for s in (1, -1):
        env = {j: direct[s, j] if j < 2 else q.add(j + 1, s * (j + 9)) for j in range(8)}
        x.emit(q, arm, env, (1 << len(arm.p.ops)) - 1)
        out.extend(env[abs(j) - 1] * (1 if j > 0 else -1) for j in arm.p.outputs)
    q.outputs = [q.scale(t, 1) for t in out]
    q.check()
    return best, dict(price=len(q.ops) - 16, ops=q.ops, outputs=q.outputs, ledger=q.ledger())


def run(times, inputs):
    return a.run(times, inputs, Path(__file__).parent, replay)

"""One early gate with two mixed parents. Replay using a raw difference."""

from pathlib import Path

from ..nineteen import walsh as a


def replay(lib):
    x = a.x
    i = min(range(len(lib)), key=lambda i: len(lib[i].p.ops))
    arm = lib[i]
    best = x.compose(lib, [(i, 255, 255)] * 2, (i, i))
    q = x.Program(16)
    if arm.p.ops[0] != (-1, 2, 0):
        raise ArithmeticError("difference")
    # First two crossings feed a live third crossing in the plus tail.
    # Choose a boundary that actually uses both roots and the difference
    # or computes the first raw operation solely for the latter.
    left = q.add(1, 9)
    right = q.add(2, 10)
    mixed = q.add(-left, right)
    out = []
    for sign in [1, -1]:
        env = {j: q.add(j + 1, sign * (j + 9)) for j in range(2 if sign > 0 else 0, 8)}
        mask = (1 << len(arm.p.ops)) - 1
        if sign > 0:
            env.update({0: left, 1: right, 8: mixed})
            mask ^= 1
        x.emit(q, arm, env, mask)
        out.extend(env[abs(j) - 1] * (1 if j > 0 else -1) for j in arm.p.outputs)
    q.outputs = [q.scale(t, 1) for t in out]
    q.check()
    return best, dict(price=len(q.ops) - 16, ops=q.ops, outputs=q.outputs, ledger=q.ledger())


def run(times, inputs):
    return a.run(times, inputs, Path(__file__).parent, replay)

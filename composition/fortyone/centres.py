"""Restrict each generic circuit stratum to a rank-three address image."""

from ..forty.circuits import run as classify


def run(times, inputs):
    z = classify(times, inputs)
    out = []
    for h in (7, 11, 13, 14, 15):
        masks = [i for i in range(1, 16) if (i & h).bit_count() % 2 == 0]
        axes = [i for i in masks if not i & 3 or not i & 12]
        assert len(axes) == 2 and any(i < 4 for i in axes) and any(i >= 4 for i in axes)
        cases = []
        for U, groups, _ in z["classes"]:
            blocks = [sorted({i + 1 for i in g} & set(masks)) for g in groups]
            blocks = [g for g in blocks if g]
            # One point on a line is observed twice, with identical
            # vector value. Its whole contribution vanishes.
            cap = sum(len(g) for g in blocks if len(g) >= 2)
            assert cap <= 4
            cases.append([U, blocks, cap])
        out.append([h, masks, axes, cases])
    return out

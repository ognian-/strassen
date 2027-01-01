"""Finite product frames and their contextual closure under the two real cuts."""

from ..sixtyone import waves_law as law
from ._write import emit

T = law.T


def run():
    A = T.A
    B = T.B
    f = T.compose
    g = f(B, A)
    h = f(B, f(A, B))
    assert f(A, h) == f(h, A)
    H = law.powers(A)
    K = law.powers(h)
    P = law.powers(g)
    group = {f(f(a, b), c) for a in H for b in K for c in [T.I, B]}
    frame = {f(z, a): j for j, z in enumerate(P) for a in H}
    assert len(group) == 32 and set(frame) == group and len(P) == 8
    transitions = [[frame[f(d, p)] for p in P] for d in (A, B)]
    assert all(
        v[frame[p]] == frame[f(d, p)]
        for d, v in zip((A, B), transitions, strict=True)
        for p in group
    )
    calibration = (0, 0, 0, 0, 1, 2)
    pairs = []
    for z in P:
        p = [law.alphas(b, z)[0] for b in law.bitkeys(calibration)]
        pairs.append(p)
    assert len({tuple(p) for p in pairs}) == 8
    classes = []
    for i in [6, 7, 8]:
        classes.append([frame[law.motion(w)] for w in law.family(i)])
    return {"cuts": transitions, "trial": pairs, "returned": classes}


if __name__ == "__main__":
    emit(run)

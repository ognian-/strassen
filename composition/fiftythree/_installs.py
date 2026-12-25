"""Installation sources inherited from both three-arm optimizers."""

from itertools import product

from ..fortyfive.dispatch import run as physical
from .common import old, past

PAIR = ((4, 244, 1), (4, 245, 0))


def scenarios():
    base = past(41, "dispatch")[1][-1][-2][1][1]
    add = past(47, "dispatch")[0][-1][1]
    data = {t: H for x, t, n, G, H, k in past(32, "fold")["literal"]}
    for tags, *_ in past(51, "dispatch"):
        for switches in product([0, 1], repeat=len(tags)):
            setups = []
            for tag, b in zip(tags, switches):
                options = base if (tag == 16) == bool(b) else add
                k, parts, h = next(r for r in options if r[0] == tag)
                if k == 16 and b:
                    parts = [199]
                    h = [[i, j] for i, j in h if data[k][i][j] == 199]
                setups.append([k, parts, h])
            if sum(switches) <= 1:
                change = tags[switches.index(1)] if any(switches) else None
                assert setups == next(
                    row[2] for row in old("dispatch") if row[:2] == [tags, change]
                )
            yield setups


def solve(I, cap, edits, full):
    z = physical(
        {},
        None,
        installs=I,
        deviation=set(),
        seal_prefix=246 if edits is not None else 0,
        seal_all=full and edits is not None,
        state_limit=cap,
        edits=edits,
    )
    if not z:
        return None
    K = {t: (S, set(map(tuple, V))) for t, S, V in z[1]}
    assert all(set(S) <= set(K[t][0]) for t, S, V in I)
    changes = sorted(
        [t, i, j]
        for t, S, V in I
        for i, j in (K[t][1] ^ set(map(tuple, V)))
        if full or i < 246
    )
    if edits is not None:
        assert len(changes) <= edits
    return [z[0], changes, z[1]]

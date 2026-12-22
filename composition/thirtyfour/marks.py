"""Upper and lower bounds when a carried tag must be checked at a reset."""

from ..thirtythree.marks import m
from .common import get


def run(times, inputs):
    _, games = m.prepare()
    result = []
    for i, depth, fee, u, v, plans in get("marks"):
        game = games[i]
        states, bit, _ = game[0]
        cases = []
        for rent, (base, _, seq) in enumerate(plans, -1):
            it = iter(seq)
            paths = []

            def replay(s, used, warm, total, tags, stage):
                a = next(it)
                if a == -2:
                    for p in (0, 1):
                        replay(s, used, warm, total, tags, p)
                    return
                if not a:
                    assert stage != 2 and any(s & ~g == 0 for g in game[stage][2])
                    paths.append((total, tags))
                    return
                x, keep = divmod(a, 4)
                need = int(bool(x & bit)) + 2 * int(bool(x & (bit >> 1)))
                reset = bool(used & x)
                bill = (
                    x.bit_count()
                    + bool(keep)
                    + fee * bool(need & ~warm)
                    + (fee + 1) // 2 * ((need & ~warm) == 3)
                    + rent * (keep == 3)
                )
                # The check applies to each tag actually reused or retained.
                count = ((need | keep) & warm).bit_count() if reset else 0
                masks = {}
                for j, q in enumerate(states):
                    if s >> j & 1:
                        h = (x & q).bit_count()
                        masks[h] = masks.get(h, 0) | 1 << j
                for k, r in sorted(masks.items()):
                    replay(
                        r,
                        x if reset else x | used,
                        keep,
                        total + bill,
                        tags + count,
                        stage,
                    )

            replay((1 << len(states)) - 1, 0, 1, 0, 0, 2)
            assert max(t for t, n in paths) == base and next(it, None) is None
            cases.append(
                [base, max(t + n for t, n in paths), max(paths, key=lambda r: sum(r))]
            )
        result.append([i, depth, fee, cases])
    return result

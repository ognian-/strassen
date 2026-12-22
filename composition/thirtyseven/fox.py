"""A new fault can delete either of the paid instruments."""

from .common import get, past
from itertools import combinations


def run(times, inputs):
    trials = get("fox")[0]
    rays = {tuple(g[0]): len(cert) for g, _, cert, left in get("rays") if not left}
    failed = {tuple(g[0]): bad for g, bad, *_ in trials if bad}
    assert len(failed) + len(rays) == len(trials)
    wins = []
    losses = []
    for a, b in combinations(sorted(set(failed) | set(rays)), 2):
        bad = next((x for x in (a, b) if x in failed), None)
        if bad:
            losses.append([a, b, bad, failed[bad]])
        else:
            wins.append(
                [
                    a,
                    b,
                    [next(q[2] for q in trials if tuple(q[0][0]) == x) for x in (a, b)],
                ]
            )
    assert len(wins) == 3
    return dict(pairs=wins, failed=losses, old_failure=past(35, "fox")["repairs"][0][0])

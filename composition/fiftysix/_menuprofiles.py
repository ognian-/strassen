"""Reissue actual and posted display charges at each possible stopping time."""

import argparse
import json
from itertools import accumulate
from pathlib import Path

from ..fortyseven.common import past
from ._receipts import check
from .menuclock import offer

MS = 10**6


def spread(values, n):
    a, b = sorted(values)
    l, r = (45 * n - 1) * MS, (55 * n - 1) * MS
    # The smallest interval containing both gains and one lawful
    # common reference. Its length is the regret perturbation bound.
    u = max(l, min(r, a))
    return u, max(u, b) - min(u, a)


def stopcost(runs, program, common):
    cap, bench, terminal, _, exact, premium, _, early = program

    def audit(plan, unknown):
        charged = posted = change = loss = excess = 0
        out = []
        for i, (job, decision) in enumerate(zip(runs, plan, strict=True)):
            n, pair, _, early, now = job
            mask, p, q, v, action, tariff, _, _ = decision
            fixed = tariff * MS
            actual = (40 * mask.bit_count() + 70 * v) * MS + p * early + q * now
            charged += actual
            posted += fixed
            excess += actual - fixed
            ref = (pair[0][0] + pair[1][0]) / 2 if common else None
            g = [(ref if common else py) - c - load for py, c, load, *_ in pair]
            _u, delta = spread(g, n)
            G = [0, *[a - b * MS for a, b in zip(g, offer(i), strict=True)]]
            loss += max(G) - G[action]
            change += delta
            pending = scheduled = 0
            if i + 1 < len(plan) and plan[i + 1][1]:
                scheduled = (40 * plan[i + 1][0].bit_count() + 35) * MS
                pending = scheduled + runs[i + 1][3] - 35 * MS
            raw = charged + pending
            published = posted + scheduled
            assert published <= cap * MS
            limit = (
                (bench[i + 1] + premium) * MS
                if unknown
                else terminal * MS
                if i == 8
                else None
            )
            if limit is not None:
                assert loss + raw <= limit + change + excess + pending - scheduled
            out.append(
                [
                    i + 1,
                    loss,
                    raw,
                    published,
                    limit,
                    change,
                    raw > cap * MS,
                    limit is not None and loss + raw > limit,
                ]
            )
        return out

    return [audit(exact, False), audit(early, True)]


def detail(receipt):
    table = check("menuclock", receipt)
    modes = past(56, "menugame")["modes"]
    answers = []
    for mode, cases in modes.items():
        for case in cases:
            for common in (False, True):
                for i, series in zip(
                    (4, 7), stopcost(table["runs"], case, common), strict=True
                ):
                    reference = next(
                        z for z in table["costs"] if z[:3] == [mode, case[0], i]
                    )[3]
                    assert series[-1][1] + series[-1][2] == reference[6 + 2 * common]
                    answers.append([mode, case[0], i, common, series])
    data = json.loads(Path(receipt).read_text())
    checks = [[z[3][:3] for z in pair] for pair in data["workers"]]
    return {
        "timers": table,
        "prefixes": answers,
        "checks": checks,
        "installed": list(
            accumulate((r[1][0][4] for r in table["runs"]), initial=-table["build"][0])
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt")
    print(json.dumps(detail(parser.parse_args().receipt), indent=2))

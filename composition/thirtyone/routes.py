"""Choose an extra reading separately on each first answer and retain both."""

from functools import cache
from itertools import chain

from ..thirty.common import earlier
from ..twentynine.routes import e, p
from .common import old


def solve(side, mirror, changed):
    frames = p.old.catalog()[side, 2]
    allwords = sorted(set(chain.from_iterable(p.words(side, n) for n in p.HORIZONS)))
    best = [None] * 5
    for w in allwords:
        physical = {}
        for channel in (0, 1):
            for tag in p.old.signatures():
                raw = [
                    p.old.reading(tag, p.old.spelling(frame, w, channel))
                    for frame in frames
                ]
                for i, col in enumerate(zip(*raw)):
                    key = tuple(
                        p.old.cells([col[k] for k in perm])
                        for perm in [range(6), mirror]
                    )
                    physical.setdefault(key, (channel, tag, i))
        meter = p.old.plus(p.UNIT, p.meter(frames, w))
        bills = {k: [[] for _ in range(5)] for k in physical}
        for z, perm in enumerate([tuple(range(6)), tuple(mirror)]):
            for n in p.HORIZONS:
                choices = []
                for u, v in sorted(frames[0]["charges"]):
                    if u != w[-1]:
                        continue
                    paid = p.old.plus(meter, p.meter(frames, (u, v)))
                    window = w + (v,) if changed else w
                    for split, (_, info) in p.readings(side, window, perm).items():
                        choices.append((v, paid, split, info))

                @cache
                def cell(h):
                    # Stop without paying, or append exactly one edge and read.
                    stop = p.continuation(side, n, h, w[-1], meter)
                    scores = [(r[0], ()) for r in stop]
                    for v, paid, split, info in choices:
                        parts = [g & h for g in split if g & h]
                        if len(parts) == 1:
                            continue
                        branches = [
                            p.continuation(side, n, g, v, p.old.plus(paid, p.UNIT))
                            for g in parts
                        ]
                        for k in range(5):
                            val = max(b[k][0] for b in branches)
                            if val < scores[k][0]:
                                scores[k] = (
                                    val,
                                    (v, info, parts, [b[k][1] for b in branches]),
                                )
                    return scores

                for cuts in physical:
                    for k in range(5):
                        actions = [cell(h)[k] for h in cuts[z]]
                        bills[cuts][k].append([max(a[0] for a in actions), actions])
        for cuts, name in physical.items():
            for k, log in enumerate(bills[cuts]):
                cand = [max(x[0] for x in log), w, name, log]
                if best[k] is None or cand[0] < best[k][0]:
                    best[k] = cand
    return best


def journey():
    rows = earlier("exchange")["rows"]
    out = []
    for tag in ("late1", "late2"):
        for metric in range(3):
            # One preselected route to the designated goal per reply. All
            # six placements have a physical fee, even on untrained routes.
            policies = []
            for cut in range(1, 64, 2):
                if not all((cut & h).bit_count() == 1 for h in (12, 18, 33)):
                    continue
                arms = []
                for bit in (cut, 63 ^ cut):
                    offers = []
                    for row in rows:
                        case = tuple(row["case"])
                        if not bit >> case[1] & 1:
                            continue
                        series = row["targets"][tag][metric]
                        e.verify(case, tag, metric, series)
                        for record in series[:2]:
                            if not record:
                                continue
                            fee = record[0] - row["base"][metric]
                            assert list(e.travel(case, record[4])) == record[5]
                            offers.append([fee, record[5], case, record[4]])
                    arms.append(offers)
                for u in arms[0]:
                    for v in arms[1]:
                        if len(u[3]) > 1 and u[3][:2] == v[3][:2]:
                            policies.append(
                                [
                                    max(u[0], v[0]),
                                    u[0] + v[0],
                                    sum(a[1][1] for a in (u, v)),
                                    cut,
                                    [u, v],
                                ]
                            )
            out.append([tag, metric, len(policies), min(policies, default=None)])
    return out


def run(times, inputs):
    result = [
        [solve(i, earlier("paths")["mirror"], changed) for i in range(2)]
        for changed in (False, True)
    ]
    return dict(routes=result, exchange=journey(), control=old("routes")["exchange"])

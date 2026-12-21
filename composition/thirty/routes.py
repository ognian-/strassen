"""Choose an extra reading separately on each first answer and retain both."""

from functools import cache
from itertools import chain

from ..twentynine.routes import e, p
from .common import earlier, old


def solve(side, mirror):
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
                options = p.price(side, n, perm)(w)

                @cache
                def cell(h):
                    # Evaluate all common continuations for just this reply.
                    r = p.outcomes(side, n, meter, (h,), options)[1]
                    return [
                        min((a[2][k], j) for j, a in enumerate(r)) for k in range(5)
                    ]

                for cuts in physical:
                    for k in range(5):
                        actions = []
                        for h in cuts[z]:

                            def price(second):
                                parts = [h & g for g in second[z] if h & g]
                                fee = int(len(parts) > 1)
                                return (
                                    max(cell(y)[k][0] for y in parts) + fee,
                                    fee,
                                    physical[second] if fee else (),
                                    [(y, cell(y)[k][1]) for y in parts],
                                )

                            actions.append(min(map(price, physical)))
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
                        for record in series[:1]:
                            if not record:
                                continue
                            fee = record[0] - row["base"][metric]
                            assert list(e.travel(case, record[4])) == record[5]
                            offers.append([fee, record[5], case, record[4]])
                    arms.append(min(offers))
                policies.append(
                    [max(r[0] for r in arms), sum(r[0] for r in arms), cut, arms]
                )
            out.append([tag, metric, min(policies)])
    return out


def run(times, inputs):
    result = [solve(i, earlier("paths")["mirror"]) for i in range(2)]
    for x, y in zip(result, old("routes")["paths"]):
        assert all(r[0] <= b[1][2] for r, b in zip(x, y))
    return dict(routes=result, exchange=journey())

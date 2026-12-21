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

                def grow(path, meter):
                    if len(path) > 1:
                        yield path, meter
                    if len(path) > changed:
                        return
                    for u, v in sorted(frames[0]["charges"]):
                        if u == path[-1]:
                            yield from grow(
                                (*path, v), p.old.plus(meter, p.meter(frames, (u, v)))
                            )

                for path, paid in grow((w[-1],), meter):
                    window = w + path[1:]
                    for split, (_, info) in p.readings(side, window, perm).items():
                        choices.append((path, paid, split, info))

                @cache
                def cell(h):
                    # Stop without paying, or append up to two edges and read.
                    stop = p.continuation(side, n, h, w[-1], meter)
                    scores = [(r[0], ()) for r in stop]
                    for v, paid, split, info in choices:
                        parts = [g & h for g in split if g & h]
                        if len(parts) == 1:
                            continue
                        branches = [
                            p.continuation(side, n, g, v[-1], p.old.plus(paid, p.UNIT))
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


@cache
def alternate(case, w, metric, tag, index):
    from collections import defaultdict

    adj = defaultdict(dict)
    for i, j, c in e.edges(case):
        adj[i][j] = c[metric]
    out = {w}
    g = e.graph(case)
    for i in range(1, len(w) - 1):
        a, b, c = w[i - 1 : i + 2]
        for j in sorted(adj[a]):
            if j in (w[0], b) or c not in adj[j]:
                continue
            if adj[a][b] + adj[b][c] != adj[a][j] + adj[j][c]:
                continue
            y = w[:i] + (j,) + w[i + 1 :]
            if case[3] not in y:
                continue
            obs = e.old.reading(tag, e.old.spelling(g, y, case[2]))
            if e.old.selections(obs)[index]:
                out.add(y)
    return sorted(out)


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
                        for index, record in enumerate(series[:2]):
                            if not record:
                                continue
                            fee = record[0] - row["base"][metric]
                            assert list(e.travel(case, record[4])) == record[5]
                            for path in alternate(
                                case, tuple(record[4]), metric, tag, index
                            ):
                                offers.append([fee, e.travel(case, path), case, path])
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
            for n in range(1, 8):
                table = [
                    t
                    for t in policies
                    if len(t[-1][0][3]) > n
                    and t[-1][0][3][: n + 1] == t[-1][1][3][: n + 1]
                ]
                out.append([tag, metric, n, len(table), min(table, default=None)])
    return out


def run(times, inputs):
    result = [
        [solve(i, earlier("paths")["mirror"], changed) for i in range(2)]
        for changed in (2,)
    ]
    return dict(routes=result, exchange=journey(), control=old("routes")["exchange"])

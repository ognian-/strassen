"""One physical split and one paid relabelling on the route union."""

from itertools import chain

from ..twentyeight import exchange as e
from ..twentyeight import paths as p
from .common import old


def early():
    answers = []
    for r in old("exchange")["rows"]:
        case = tuple(r["case"])
        verified = []
        for tag in ["late1", "late2"]:
            for i, series in enumerate(r["targets"][tag]):
                e.verify(case, tag, i, series)
                verified.append([series[0][0] - r["base"][i], series[0][5]])
        answers.append([case, verified])
    pairs = [12, 18, 33]
    # One physical placement bit selects exactly one of each complementary pair.
    masks = [a for a in range(1, 64, 2) if all((a & b).bit_count() == 1 for b in pairs)]
    assert len(masks) == 4
    price = []
    for a in masks:
        labels = []
        for t in (a, 63 ^ a):
            group = [v for case, v in answers if t >> case[1] & 1]
            labels.append([min(row[i] for row in group) for i in range(6)])
        price.append([a, labels])
    return price


def search(side, mirror):
    frames = p.old.catalog()[side, 2]
    allwords = sorted(set(chain.from_iterable(p.words(side, n) for n in p.HORIZONS)))
    prices = []
    for perm in [tuple(range(6)), tuple(mirror)]:
        choices = {n: p.price(side, n, perm) for n in p.HORIZONS}
        tab = {}
        for w in allwords:
            meter = p.old.plus(p.UNIT, p.meter(frames, w))
            readings = p.readings(side, w, perm)
            for n in p.HORIZONS:
                options = choices[n](w)
                for parts in readings:
                    key = w, n, parts, 0
                    z = p.family(
                        p.outcomes(side, n, meter, parts, options),
                        parts,
                        (0, 1, 2, 3),
                        True,
                    )
                    tab[key] = [x[0] if x else p.INF for x in z]
        prices.append(tab)
    solution = []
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
        for cuts, name in physical.items():
            for n in p.HORIZONS:
                assert all((w, n, c, 0) in t for t, c in zip(prices, cuts))
            for k in range(5):
                fixed = []
                change = []
                for idx, tab in enumerate(prices):
                    for n in p.HORIZONS:
                        first = cuts[idx]
                        u = tab[w, n, first, 0][k]
                        fixed.append(u)
                        # Discard the first coordinate and pay for a new one
                        # before deciding on the subsequent route.
                        low = min(
                            (tab[w, n, s[idx], 0][k] + int(first != s[idx]), v)
                            for s, v in physical.items()
                        )
                        change.append(low)
                solution.append(
                    [k, max(fixed), max(x for x, v in change), w, name, change]
                )
    return [
        [min((r for r in solution if r[0] == k), key=lambda r: r[j]) for j in (1, 2)]
        for k in range(5)
    ]


def run(times, inputs):
    panel = old("paths")
    return dict(
        exchange=early(), paths=[search(side, panel["mirror"]) for side in (0, 1)]
    )

"""Literal directed rotations, labelled shear channels and shortest trips."""

from collections import Counter
from functools import lru_cache
from itertools import pairwise, product
from time import perf_counter

from ..twentysix import exchange as old
from ..twentysix import paths as p
from .common import XXIII, XXIV, XXV, get


def rotate(shapes, edges):
    clades = [{x | y for x, y in a} for a in shapes]
    label = {}
    for i, j in edges:
        (a,) = clades[i] - clades[j]
        (b,) = clades[j] - clades[i]
        sign = 1 if (a & -a) < (b & -b) else -1
        assert a & b and a & ~b and b & ~a
        left = ((a | b) & -(a | b)).bit_length() - 1
        label[i, j] = sign, left
        label[j, i] = -sign, left
    return label


def itinerary(goal, choices):
    for v in goal:
        for x in choices[v]:
            yield 0, x
            for y in choices[v]:
                yield 1 + (y == x), x + y[-2::-1]


@lru_cache(None)
def catalog():
    before = get("paths", XXV)
    prior = {tuple(r["cells"]): r for r in get("paths", XXIV)["grid"]}
    grid = get("grid", XXIV)["rows"]
    known = get("paths")
    shapes, edges = p.graph()
    orientations = rotate(shapes, edges)
    mirror = get("paths", XXIII)["geometry"]["mirror"]
    frames = {}
    for i, (g, r) in enumerate(zip(grid, before["records"], strict=True)):
        counts = {(a, b): k for a, b, k in r["tables"]}
        mark = prior[tuple(g["sites"])]["bits"]
        for side, plan in enumerate(r["plans"]):
            root = plan["root"]
            distances, _, _, moves = p.old.transport(root, shapes, counts, edges, mark)
            prev, choices = p.tight(plan, moves)
            assert [r["mask"], root, prev] == known["predecessors"][2 * i + side]
            charges = {e: sum(v) for e, v in moves.items()}
            labels = {}
            for (a, b), (_, mix, z) in moves.items():
                direction, left = orientations[a, b]
                assert orientations[mirror[a], mirror[b]][0] == -direction
                labels[a, b] = direction * (1 + mix % 2), direction * (1 + left % 2)
                assert charges[a, b] - charges[b, a] == r["rule"][b] - r["rule"][a]
            for n in (2, 4, 5):
                frame = next(
                    f for f in known["roots"][side]["frames"] if f["start"] == n
                )
                terms = [n * x + d for x, d in zip(r["rule"], distances)]
                goals = p.old.opt(terms)
                assert goals == frame["goals"][i]
                trips = sorted(set(itinerary(goals, choices)))
                assert sum(h == 0 for h, w in trips) == frame["paths"][i]
                assert sum(h > 0 for h, w in trips) == sum(
                    len(choices[v]) ** 2 for v in goals
                )
                frames.setdefault((side, n), []).append(
                    dict(
                        root=root,
                        terms=terms,
                        goals=goals,
                        rule=r["rule"],
                        labels=labels,
                        charges=charges,
                        trips=trips,
                    )
                )
    return frames


def spelling(g, w, channel=0):
    return tuple(g["labels"][e][channel] for e in pairwise(w))


@lru_cache(None)
def signatures():
    panel = get("exchange")

    def unpack(v):
        return tuple((i, tuple(map(tuple, x))) for i, x in v)

    (gap,) = old.gap_records(panel)
    v = old.signatures(unpack(gap[3]), unpack(gap[4]), old.setup())
    return {"gap": v, **{f"late{i}": old.placement(f"late{i}") for i in range(1, 5)}}


def selections(v):
    x, y = v[:9], v[9:]
    return x != y, sum(x) != sum(y)


def search(keys, words):
    # Positive rotation lengths. Each legal word terminates at the root,
    # so future legality only needs the nine current blocks.
    root, step, read = old.physical(keys)
    assert all(w and all(v == w or v[: len(w)] != w for v in words) for w in words)
    best = {root: 0}
    bins = {0: {root: (1, 1, ())}}
    layer = []
    first = [None, None]
    while bins:
        d = min(bins)
        items = bins.pop(d)
        count = 0
        for state, (ways, real, word) in items.items():
            if d != best[state]:
                continue
            count += 1
            r = read(state)
            for i, yes in enumerate(selections(r)):
                if not yes:
                    continue
                if first[i] is None:
                    first[i] = [d, 0, 0, 0, word, r]
                if first[i][0] == d:
                    first[i][1] += 1
                    first[i][2] += ways
                    first[i][3] += real
            if first[1]:
                continue
            for index, (w, num) in enumerate(words.items()):
                dest = old.replay_word(state, step, w)
                cost = d + len(w)
                if dest in best and best[dest] < cost:
                    continue
                best[dest] = cost
                table = bins.setdefault(cost, {})
                a, b, c = table.get(dest, (0, 0, word + (index,)))
                table[dest] = a + ways, b + real * num, c
        if count:
            layer.append([d, count])
        if first[1]:
            break
    for hit in first:
        if hit:
            d, _, _, _, seq, rank = hit
            w = sum((list(words)[i] for i in seq), ())
            assert d == len(w) and read(old.replay_word(root, step, w)) == rank
    return dict(layers=layer, first=first)


@lru_cache(None)
def reading(tag, w):
    start, step, read = machine(tag)
    return read(old.replay_word(start, step, w))


@lru_cache(None)
def machine(tag):
    return old.physical(signatures()[tag])


def check():
    panel = get("exchange")
    # Replay every old free and physical shortest witness with its actual
    # pair of transport signatures. Rebuild the constrained delayed search.
    census = Counter()
    for label, i, j, pair, other, free, phys, count in panel["certificates"]:

        def unpack(v):
            return tuple((d, tuple(map(tuple, x))) for d, x in v)

        keys = old.signatures(unpack(pair), unpack(other), old.setup())
        w, x, y = free
        assert [old.e.law(k)[2](tuple(w)) for k in keys] == [x, y] and x != y
        start, step, read = old.physical(keys)
        w, a, b = phys
        assert old.totals(read, old.replay_word(start, step, w)) == (a, b) and a != b
        census[len(free[0]), len(w)] += count
    gap = panel["check"]["gap"]
    assert gap[2:] == [[[1, 1], 6, 5], [[1, 1, 1], 33, 36]]
    for n in (1, 2):
        assert all(
            not selections(reading("gap", w))[1]
            for w in product(old.ALPHABET, repeat=n)
        )
    import json

    for i, prior in enumerate(panel["transfer"]["panels"]["late1"]["results"]):
        result = old.single_block(signatures()["late1"], i)
        assert json.loads(json.dumps(result)) == prior
        assert (len(result[0][0]), result[2]) == (28, 30)
    return sorted(census.items())


def run(times, inputs):
    started = perf_counter()
    control = check()
    times["witnesses"] = perf_counter() - started
    started = perf_counter()
    dictionaries = {}
    sections = []
    words = {}
    for (side, n), frames in sorted(catalog().items()):
        for placement, v in enumerate(frames):
            for channel in (0, 1):
                cases = []
                for status, w in v["trips"]:
                    z = spelling(v, w, channel)
                    [reading(tag, z) for tag in signatures()]
                    if z not in words:
                        words[z] = len(words)
                    cost = sum(v["charges"][e] for e in pairwise(w))
                    cases.append([status, w, words[z], cost])
                refs = []
                for exact in (False, True):
                    counts = Counter(
                        spelling(v, w, channel)
                        for h, w in v["trips"]
                        if h > exact and len(w) > 1
                    )
                    key = tuple(sorted(counts.items()))
                    if key not in dictionaries:
                        dictionaries[key] = len(dictionaries)
                    refs.append(dictionaries[key])
                sections.append([side, n, placement, channel, cases, refs])
    single = []
    for w in words:
        single.append([w, [reading(tag, w) for tag in signatures()]])
    summary = []
    for channel in range(2):
        for j, tag in enumerate(signatures()):
            best = []
            for kind in (0, 1, 2):
                allowed = [
                    (len(w) - 1, c, i, k)
                    for i, (_, _, _, ch, rows, _) in enumerate(sections)
                    if ch == channel
                    for k, (h, w, t, c) in enumerate(rows)
                    if (h == 0 if kind == 0 else h >= kind)
                ]
                tests = []
                for metric in (0, 1):
                    hits = [
                        r
                        for r in allowed
                        if selections(single[sections[r[2]][4][r[3]][2]][1][j])[metric]
                    ]
                    tests.append([len(hits), min(hits) if hits else None])
                best.append([len(allowed), *tests])
            summary.append([channel, tag, best])
    times["trips"] = perf_counter() - started
    started = perf_counter()
    loops = []
    for options in dictionaries:
        loops.append(
            [options, [search(keys, dict(options)) for keys in signatures().values()]]
        )
    times["returns"] = perf_counter() - started
    return dict(
        control=control,
        categories=list(signatures()),
        trips=sections,
        words=single,
        summary=summary,
        loops=loops,
    )

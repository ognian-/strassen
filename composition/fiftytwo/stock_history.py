"""Recheck XLIV to LI on XLIII's canonically signed complement."""

from collections import Counter, defaultdict
from importlib import import_module
from types import SimpleNamespace
from unittest.mock import patch

from ..fortythree import stock
from ._canonical import verify
from .common import past

SEARCHES = (
    "fortyfour.duplicate",
    "fortyfive.stock",
    "fortysix.stock",
    "fortyseven.stock",
    "fortyeight.stock",
    "fortynine.stock",
    "fifty.stock",
    "fiftyone.stock",
)


def audit(records, bank, near, selector):
    # Collect the *proposed* orders first. The old replay aborts as soon
    # as a single one exceeds the height cap. Filter heights, then verify
    # the remaining words against the real bank and physical columns.
    def propose(steps):
        proposed.append(tuple(steps))

    shadow = SimpleNamespace(
        G=bank.G, Z=bank.Z, live=bank.live, sealed=bank.sealed, hydrate=propose
    )

    def fetch(times, inputs, fn):
        for seq, k in records:
            fn(list(seq), k, shadow, near)

    changes = []
    candidates = {}
    for j, q in enumerate(SEARCHES, 44):
        module = import_module(".." + q, package=__package__)
        source = past(j, q.split(".")[1])
        proposed = []
        with patch.object(stock, "run", fetch):
            result = module.run({}, None)
        if j < 49:
            key = "trials" if j < 46 else "counts"
            before = source[key]
            after = dict(result[key])
            if j < 46:
                candidates[j] = result["solutions"]
                assert proposed == [tuple(word) for k, i, word in candidates[j]]
                n = len(proposed)
            else:
                n = after.get("completed", 0)
        else:
            before, after = source[0], result[0]
            n = after.get("win", 0)
        changes.append([j, before, after, n])

    limit = int(bank.interface["peak_ceiling"])
    before = set(records)
    joins = {}
    splits = defaultdict(set)
    words = {}
    sizes = Counter()
    covered = defaultdict(set)
    for j, rows in candidates.items():
        for i, k, steps in rows:
            # XLIV counts the inserted split as an event. XLV stores the
            # zero-based last original event preceding the inverse split.
            end = k + int(j == 45)
            assert steps[end + 1] == steps[i][::-1]
            seq = tuple(steps[:i] + steps[i + 1 : end + 1] + steps[end + 2 :])
            assert (seq, i) in before
            place = (seq, i, end)
            h = len(bank.live)
            heights = []
            for a, b in steps:
                h += len(b) - len(a)
                heights.append(h)
            if j == 44:
                splits[place].add(steps[i])
            else:
                assert place not in joins
                joins[place] = steps[i], heights
            peak = max(heights)
            sizes[j, peak] += 1
            if peak <= limit:
                covered[j].add(seq)
                words[tuple(steps)] = j

    assert joins.keys() == splits.keys()
    (family,) = {frozenset(S) for S in splits.values()}
    (contraction,) = {q for q, H in joins.values()}
    # In a split the height is higher by exactly two throughout the open interval.
    intervals = Counter()
    for (seq, i, end), (q, H) in joins.items():
        out = max(H[:i] + H[end + 1 :])
        inside = max(H[i : end + 1])
        intervals[end - i, out, inside] += 1
    forecast = Counter()
    for (_, out, inside), n in intervals.items():
        forecast[44, max(out, inside + 2)] += n * len(family)
        forecast[45, max(out, inside)] += n
    assert forecast == sizes
    assert len(words) == sum(n for (j, h), n in sizes.items() if h <= limit)

    V = sorted(
        set(bank.live)
        | {v for word in words for op in word for side in op for v in side}
    )
    idx = {v: i for i, v in enumerate(V)}

    def key(side):
        return tuple(sorted(idx[v] for v in side))

    coded = {
        tuple((key(a), key(b)) for a, b in word): [(j,)] for word, j in words.items()
    }
    target = Counter(bank.live)
    for a, b in next(iter(words)):
        target.subtract(a)
        target.update(b)
    assert all(n in (0, 1) for n in target.values())
    physical = verify(bank, selector, coded, V, key(+target), every_single=False)

    def sparse(v):
        return [[i * x for i, x in enumerate(a, 1) if x] for a in v]

    (donor,) = {q[0][0] for q in family}
    assert donor in contraction[0]
    return {
        "changes": changes,
        "limit": limit,
        "peaks": sorted(sizes.items()),
        "covered": [[j, len(s)] for j, s in sorted(covered.items())],
        "intervals": sorted(intervals.items()),
        "donor": sparse(donor),
        "join": [list(map(sparse, side)) for side in contraction],
        "splits": [list(map(sparse, q[1])) for q in sorted(family)],
        "verified": physical,
    }


def run(times, inputs):
    result = {}
    records = []

    def visit(seq, k, bank, near):
        records.append((tuple(seq), k))

    def replay(bank, near, selector):
        result.update(audit(records, bank, near, selector))

    stock.run(times, inputs, visit, normalize=True, audit=replay)
    return result

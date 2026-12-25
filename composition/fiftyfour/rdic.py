"""First maximum under legal patch outages and simultaneous source splits."""

from collections import Counter
from itertools import combinations
from time import perf_counter

from ._rdic import Catalogue, Trial, merge, paint
from .common import old, past

SPECIAL = (10854, 11319, 11754)


def controls():
    d = past(52, "rdic")
    ref = {
        i: [t["base"], [q[4] for q in t["rows"]], t["rows"][0][3]]
        for k in ("training", "held")
        for i, *_, t in d[k]
    }
    for r in old("addressesrd")["tests"]:
        ref[r["source"]] = [r["baseline"], r["charges"], r["width"]]
    return ref


def commit(v, cut):
    # To handle deleting any one patch take the top two in the
    # lexicographic ranking, including the first runner-up class.
    key = lambda j: v.trials[j][3]
    rows = sorted(range(cut), key=key)
    primary = key(rows[0])
    secondary = key(rows[1])
    tied = [i for i in rows if key(i) == primary]
    access = [i for i in rows if key(i) <= secondary]
    dest = {v.trials[i][2] for i in access}
    # One sequential scan, accumulating all tied lists in parallel.
    sums = Counter()
    for (a, k), b in v.base.items():
        for d in dest:
            if a in d:
                sums[d] += b

    def score(i):
        return sums[v.trials[i][2]]

    eligible = sorted(access, key=lambda i: (key(i), -score(i)))
    reps = list(dict.fromkeys(v.trials[i][2] for i in tied))
    return {
        "cut": cut,
        "primary": primary,
        "tied": [[i, score(i)] for i in tied],
        "choices": eligible[:2],
        "lists": len(reps),
        "scan": len(v.base),
        "parallel": len(dest),
        "address_bits": (cut - 1).bit_length(),
        "message": (len(reps) - 1).bit_length(),
    }


def pay(saved, bills):
    i, j = saved["choices"]
    cut = saved["cut"]
    first, second = sorted(range(cut), key=lambda k: bills[k])[:2]
    base = bills[first]
    saved["minimum"] = base
    saved["bill"] = bills[i]
    # Other withdrawals leave both bills unchanged unless the sole
    # cheapest patch is being withdrawn.
    groups = Counter({bills[i] - base: cut - 2})
    for k in (i, first):
        pick = j if k == i else i
        best = second if k == first else first
        groups[bills[pick] - bills[best]] += 1
    if i == first:
        groups[bills[j] - bills[second]] -= 1
        groups[bills[i] - base] += 1
    saved["withdrawals"] = sorted((+groups).items())
    saved["withdraw_chosen"] = [bills[j], bills[second if i == first else first]]
    assert sum(groups.values()) == cut
    return saved


def row(cat, ss, ref, times):
    start = perf_counter()
    v = Trial(cat, ss)
    menus = [commit(v, cut) for cut in (64, v.batch, len(v.trials))]
    scores = [x["choices"][0] for x in menus]
    # Verify the committed choice at full width without using the
    # reduced boundary on the three difficult sources and their union.
    t = perf_counter()
    cold = None
    if ss in [(i,) for i in SPECIAL] + [SPECIAL]:
        cold = cat.audit(ss, v, [scores[-1]])
        times["reload_" + "_".join(map(str, ss))] = perf_counter() - t
    now = perf_counter()
    out = [v.evaluate([i]) for i in range(len(v.trials))]
    assert {q[0] for q in out} == {v.extra}
    bills = [q[1] for q in out]
    if cold is not None or len(ss) == 1:
        width = len(merge(cat.keys, ss)) + v.extra
        if cold is not None:
            assert cold == [width, bills[scores[-1]]]
        if len(ss) == 1:
            assert ref[ss[0]] == [v.bill, bills[: v.batch], width]
    if not ss:
        assert old("rdic")[0]["charges"] == bills[: v.batch]
    for m in menus:
        pay(m, bills)
    times["setup"] += t - start
    times["all"] += perf_counter() - now
    return {
        "selected": ss,
        "baseline": v.bill,
        "extra": v.extra,
        "history": sorted(Counter(bills).items()),
        "panels": menus,
        "readback": cold,
    }


def run(times, inputs):
    paint.cache_clear()
    cat = Catalogue(times)
    ref = controls()
    assert ref.keys() == cat.active.keys()
    times.update(setup=0, all=0)
    active = sorted(cat.active)
    samples = [()] + [(i,) for i in active] + list(combinations(active, 2)) + [SPECIAL]
    result = [row(cat, s, ref, times) for s in samples]
    return {
        "active": active,
        "counts": [len(cat.keys), len(cat.use), len(cat.universe), len(cat.bad)],
        "cases": result,
        "cache": paint.cache_info()[:2],
    }

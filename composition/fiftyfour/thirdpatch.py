"""All minimal three-way contract failures and third bill differences."""

from collections import Counter

from ._components import pieces, subset
from ._rdic import Catalogue, Trial, paint
from ._thirdpatch import solve


def run(times, inputs):
    # The graph construction records time externally, without a
    # timing-dependent decision in the enumeration.
    paint.cache_clear()
    cat = Catalogue(times)
    groups = []
    global_count = Counter()
    degrees = Counter()
    occurrence = Counter()
    for src, g, _, _ in pieces(cat):
        counts = Counter()
        money = Counter()
        width = Counter()
        examples = {}
        reports = []
        for s in subset(g):
            v = Trial(src, s)
            n, b, w, e = solve(v)
            counts.update(n)
            money.update(b)
            width.update(w)
            reports.append([s, sorted(n.items()), sorted(b.items()), sorted(w.items())])
            occurrence.update(e.keys())
            for key, ex in e.items():
                examples.setdefault(
                    key, {"mask": s, "baseline": [v.extra, v.bill], **ex}
                )
        global_count.update(
            {
                k: v * 2 ** (261 - len(g))
                for k, v in counts.items()
                if k in ("third", "hidden", "triple_refused")
            }
        )
        degrees.update(money)
        groups.append(
            {
                "group": g,
                "counts": sorted(counts.items()),
                "spectrum": sorted(money.items()),
                "widths": sorted(width.items()),
                "examples": examples,
                "settings": reports,
            }
        )
    return {
        "groups": groups,
        "all_marks": sorted(global_count.items()),
        "local_spectrum": sorted(degrees.items()),
        "affected": sorted(occurrence.items()),
    }

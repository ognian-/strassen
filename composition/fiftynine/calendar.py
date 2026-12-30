"""Collapse actual late repairs only after checking the two earlier dates."""

from collections import defaultdict
from functools import cache
from itertools import product

from ..fiftyeight.repairs import table
from ..fiftyfive.oddmotion import mask, rows
from ..fiftyseven._defect import Dual
from ..fortyseven.common import past

LOSSES = dict(zip("abcdefuv", (3, 6, 10, 11, 15, 28, 9, 22), strict=True))
PREFIX = {"X": (4, 5), "Y": (4, 12), "Z": (11, 12), "W": (11, 6)}
BANK = {"X": "abcu", "Y": "bcdeu", "Z": "cdefv", "W": "*"}
SECOND = {"X": "abc", "Z": "cdefuv"}
P1 = {"X": (5, 4), "Z": (14, 13)}


def words(layer, end):
    """Dominance for the restricted demands and a lift to all original losses."""
    supplies = defaultdict(set)
    for path, m in layer.items():
        labels = "".join(k for k, i in LOSSES.items() if m >> (i + 1) & 1)
        if labels:
            assert len(labels) == 1 or (end == 3 and labels == "uv")
            supplies[path[:2]].update(labels)
    banks, prefixes = (BANK, PREFIX) if end == 3 else (SECOND, P1)
    reduced = {}
    for p, s in supplies.items():
        groups = [k for k in banks if s <= set(banks[k].replace("*", "uv"))]
        # At end 1 other legal menus are not needed for its rectangular optimum.
        if end == 3:
            assert groups
            reduced[p] = groups
            if len(groups) == 1:
                k = groups[0]
                if s == set(banks[k].replace("*", "uv")):
                    assert (p[0] in {4, 12}) == (k in "XY")
    active = {}
    accept = dict.fromkeys(LOSSES, (1 << 31) - 1)
    for k, b in banks.items():
        for label in b:
            letters = label.replace("*", "uv")
            req = sum(1 << (LOSSES[j] + 1) for j in letters)
            path, m = max(
                (
                    (p, m)
                    for p, m in layer.items()
                    if p[:2] == prefixes[k] and m & req == req
                ),
                key=lambda pm: pm[1].bit_count(),
            )
            active[k + label] = (path, m)
            for x in letters:
                accept[x] &= m
    forward = []
    for i in range(-1, 30):
        x = next(x for x, m in accept.items() if m >> (i + 1) & 1)
        forward.append([i, x])
        if i in LOSSES.values():
            assert LOSSES[x] == i
    return {
        "words": active,
        "forward": forward,
        "menus": [
            [p, "".join(sorted(s)), reduced.get(p)] for p, s in sorted(supplies.items())
        ],
    }


def frontier(n, alphabet="abcdefuv"):
    """Consider every parent set with its individual late optimization."""
    demands = list(product(alphabet, repeat=n))
    cells = defaultdict(list)
    for i, w in enumerate(demands):
        cells["".join(w).replace("u", "*").replace("v", "*")].append(i)
    parents = ["".join(t) for t in product(BANK, repeat=n)]
    covers = defaultdict(int)
    serves = defaultdict(int)
    for i, p in enumerate(parents):
        for leaves in product(*(BANK[k] for k in p)):
            q = "".join(leaves)
            covers[q] |= 1 << i
            for w in product(*[x if x != "*" else "uv" for x in q]):
                if w in demands:
                    serves[q] |= 1 << demands.index(w)
    lists = []
    must = 0
    for j in range(len(demands)):
        possible = [q for q, m in serves.items() if m >> j & 1]
        P = 0
        for q in possible:
            P |= covers[q]
        if P.bit_count() == 1:
            must |= P
        lists.append(possible)
    free = [1 << i for i in range(len(parents)) if not must >> i & 1]
    result = {}
    counts = defaultdict(int)
    for extra in range(1 << len(free)):
        p = must + sum(b for i, b in enumerate(free) if extra >> i & 1)

        @cache
        def choose(mask, p=p):
            if mask == 0:
                return ()
            j = mask.bit_length() - 1
            best = None
            for q in lists[j]:
                if covers[q] & p:
                    rest = choose(mask & ~serves[q])
                    if rest is not None and (best is None or len(rest) + 1 < len(best)):
                        best = (q, *rest)
            return best

        selected = []
        for group in cells.values():
            part = choose(sum(1 << i for i in group))
            if part is None:
                break
            selected.extend(part)
        else:
            e = p.bit_count()
            counts[e] += 1
            if e not in result or len(result[e]) > len(selected):
                result[e] = [
                    [parents[((covers[q] & p) & -(covers[q] & p)).bit_length() - 1], q]
                    for q in selected
                ]
        choose.cache_clear()
    return {
        "forced": [k for i, k in enumerate(parents) if must >> i & 1],
        "examined": 1 << len(free),
        "feasible": sorted(counts.items()),
        "efficient": [
            [e, len(r), r]
            for e, r in sorted(result.items())
            if all(len(other) > len(r) for j, other in result.items() if j < e)
        ],
    }


def run(times, inputs):
    data = past(57, "erased")
    dual = Dual(map(tuple, data["B"]))
    sites, X, _, _ = rows(8)
    R = {mask(t): tuple(map(int, v)) for t, v in zip(sites, X, strict=True)}
    menus = {}
    for k in (1, 3):
        layers, _ = table(R, dual, data["ends"][k - 1])
        menus[str(k)] = words(layers[-1], k)
    return {
        "menus": menus,
        "full": [frontier(n) for n in (1, 2)],
        "restricted": frontier(2, "afuv"),
    }

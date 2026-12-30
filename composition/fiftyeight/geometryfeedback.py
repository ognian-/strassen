"""Two disclosures of integral requests on the fault-tolerant point menus."""

import json
from functools import lru_cache
from time import perf_counter

REQUIRES = ("geometryplaces",)


def price(menu):
    types = sorted(menu)
    places = sorted(set("".join(p for m in menu.values() for p in m)))
    pos = {name: 1 << j for j, name in enumerate(places)}
    offers = [[sum(pos[c] for c in p) for p in menu[tag]] for tag in types]
    n = 1 << len(places)
    possible = [
        sum(
            (1 << j)
            for j, roster in enumerate(offers)
            if any(v & mask == 0 for v in roster)
        )
        for mask in range(n)
    ]

    def blocks(mask):
        pivot = mask & -mask
        rest = mask ^ pivot
        b = rest
        while True:
            yield b | pivot
            if not b:
                break
            b = (b - 1) & rest

    candidates = [list(blocks(mask)) for mask in range(n)]

    @lru_cache(None)
    def rooms(task, mask):
        if not mask:
            return 0
        if task & ~possible[mask] == 0:
            return 1
        return 1 + min(
            rooms(task, mask ^ b) for b in candidates[mask] if task & ~possible[b] == 0
        )

    def visit(one, two):
        @lru_cache(None)
        def select(mask):
            if rooms(one, mask) <= 1:
                return rooms(two, mask), (mask,) if mask else ()
            options = []
            for b in candidates[mask]:
                if one & ~possible[b] or 1 + rooms(one, mask ^ b) != rooms(one, mask):
                    continue
                count, chosen = select(mask ^ b)
                options.append((count + rooms(two, b), (b, *chosen)))
            return min(options)

        result = select(n - 1)
        select.cache_clear()
        return result

    samples = []
    strict = []
    for one in range(1, 1 << len(types)):
        for two in range(one + 1, 1 << len(types)):
            if one & ~two:
                continue
            c, groups = visit(one, two)
            entry = [one, two, rooms(one, n - 1), rooms(two, n - 1), c]
            assert entry[3] <= c
            samples.append(entry)
            if entry[3] < c:
                strict.append([entry, groups])
    return {"types": types, "places": places, "proper": samples, "strict": strict}


def run(times, inputs):
    install = json.loads((inputs / "geometryplaces.json").read_text())
    out = []
    for m in install["checks"]:
        t = perf_counter()
        out.append(price(m["menu"]))
        times["degree" + str(m["marks"])] = perf_counter() - t
    return {"installations": out}

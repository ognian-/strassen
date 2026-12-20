"""Moore machines for validation and pending action with an unknown source."""

from collections import defaultdict
from ..twentyfive.targets import permute, pack, ID, run as replay
from .common import get, XXIV


def reduce_machine(edges, links, mode):
    points = sorted(edges)
    index = {x: i for i, x in enumerate(points)}
    letters = set()
    trans = []
    for p in points:
        r = defaultdict(int)
        for q, a in edges[p]:
            key = (
                (index[p], index[q], a)
                if mode == "full"
                else (index[q], a)
                if mode == "target"
                else (a,)
            )
            r[key] |= 1 << index[q]
            letters.add(key)
        trans.append(r)
    alphabet = sorted(letters)
    ids = {x: i for i, x in enumerate(alphabet)}
    todo = [(0, -1), ((1 << len(points)) - 1, pack(ID))]
    loc = {v: i for i, v in enumerate(todo)}
    arcs = []
    for mask, act in todo:
        r = defaultdict(int)
        while mask:
            i = (mask & -mask).bit_length() - 1
            mask ^= 1 << i
            for key, v in trans[i].items():
                r[key] |= v
        tab = []
        for key, v in sorted(r.items()):
            w = v, links[act, key[-1]]
            if w not in loc:
                loc[w] = len(todo)
                todo.append(w)
            tab.append((ids[key], loc[w]))
        arcs.append(tab)
    parts = [t for _, t in todo]
    sizes = []
    while True:
        canon = {}
        q = [
            canon.setdefault((parts[i], tuple((a, parts[v]) for a, v in r)), len(canon))
            for i, r in enumerate(arcs)
        ]
        sizes.append(len(set(parts)))
        if len(canon) == sizes[-1]:
            break
        parts = q
    return dict(alphabet=alphabet, states=todo, arcs=arcs, rounds=sizes, blocks=q)


def run(times, inputs):
    panel = get("targets")
    assert list(map(list, replay(times, inputs)["links"])) == panel["links"]
    edges = defaultdict(set)
    for a, b, p, d, i, *_ in get("targets", XXIV)["records"]:
        q = permute(p, a), permute(p, b)
        edges[a, b].add((q, d))
        edges[q].add(((a, b), i))
    links = {(x, y): z for x, y, z in panel["links"]}
    machines = {
        s: reduce_machine(edges, links, s) for s in ("action", "target", "full")
    }
    return dict(
        vertices=sorted(edges),
        machines=machines,
        known=sum(len(t[2]) for t in panel["by"]),
        controls=[len(panel["unique"]), len(links), panel["chain"]],
    )

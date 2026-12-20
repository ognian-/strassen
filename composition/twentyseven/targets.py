"""Source disclosure with universal physical validation."""

from collections import defaultdict
from ..twentyfive.targets import ID, pack
from ..twentysix.targets import run as replay
from .common import get, ARCHIVE, XXV
import json


def blocks(keys):
    d = {}
    return [d.setdefault(k, len(d)) for k in keys]


def machine(adj, links, parts):
    initial = defaultdict(list)
    for i, b in enumerate(parts):
        initial[b].append(1 << i)
    # A row tracks possible current endpoints separately per original
    # vertex. Obligations containing another obligation are redundant.
    start = [(tuple(v), pack(ID)) for v in initial.values()]
    states = [((), -1)] + start
    ids = {s: i for i, s in enumerate(states)}
    rows = []
    for src, t in states:
        row = []
        if src:

            def trans(m):
                dest = defaultdict(int)
                while m:
                    i = (m & -m).bit_length() - 1
                    m ^= 1 << i
                    for a, v in adj[i].items():
                        dest[a] |= v
                return dest

            ds = list(map(trans, src))
            for a in sorted(set.intersection(*(set(d) for d in ds))):
                marks = {d[a] for d in ds}
                u = tuple(
                    sorted(
                        x
                        for x in marks
                        if not any(x != y and x & y == y for y in marks)
                    )
                )
                s = (u, links[t, a])
                if s not in ids:
                    ids[s] = len(states)
                    states.append(s)
                row.append([a, ids[s]])
        rows.append(row)
    old = blocks(t for v, t in states)
    rounds = []
    while True:
        rounds.append(len(set(old)))
        new = blocks(
            (old[j], tuple((a, old[x]) for a, x in r)) for j, r in enumerate(rows)
        )
        if new == old:
            break
        old = new
    size = len(start)
    return dict(
        address=[size, (size - 1).bit_length()],
        rounds=rounds,
        classes=parts,
        states=states,
        arcs=rows,
        minimal=old,
        active=sum(bool(rows[i + 1]) for i in range(size)),
    )


def run(times, inputs):
    panel = get("targets")
    assert json.loads(json.dumps(replay(times, ARCHIVE))) == panel
    links = {(x, y): z for x, y, z in get("targets", XXV)["links"]}
    n = len(panel["vertices"])
    full = panel["machines"]["full"]["alphabet"]
    assert len(full) == len(panel["machines"]["target"]["alphabet"])
    out = {}
    for mode in ("action", "target", "full"):
        alphabet = panel["machines"][mode]["alphabet"]
        adj = [defaultdict(int) for _ in range(n)]
        for x, y, a in full:
            letter = tuple(
                [x, y, a] if mode == "full" else [y, a] if mode == "target" else [a]
            )
            adj[x][letter] |= 1 << y
        assert all(m.bit_count() == 1 for d in adj for m in d.values())
        p = [0] * n
        studies = {}
        while True:
            name = "depth" + str(len(studies))
            studies[name] = machine(
                adj,
                {
                    (x, tuple(letter)): links[x, letter[-1]]
                    for x, d in links
                    for letter in alphabet
                    if letter[-1] == d
                },
                p,
            )
            q = blocks(
                (
                    p[j],
                    tuple(
                        sorted(
                            (letter, p[m.bit_length() - 1]) for letter, m in d.items()
                        )
                    ),
                )
                for j, d in enumerate(adj)
            )
            if p == q:
                break
            p = q
        if mode == "action":
            for key, part in [
                ("exact", list(range(n))),
                ("first", blocks(x for x, y in panel["vertices"])),
                ("second", blocks(y for x, y in panel["vertices"])),
            ]:
                studies[key] = machine(
                    adj, {(x, (d,)): z for (x, d), z in links.items()}, part
                )
        out[mode] = studies
    return dict(
        universal=out,
        existential={k: v["rounds"] for k, v in panel["machines"].items()},
    )

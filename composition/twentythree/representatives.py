"""Identify equivalent windows by equality of the three permuted row codes."""

import json
from collections import defaultdict

from ..campaign22 import ARCHIVE
from ..twentytwo.isomorphisms import codes, encode, match, profile, variants


def read(key):
    return json.loads((ARCHIVE / (key + ".json")).read_text())


def groups():
    direct = {(k, v[0]) for k, v in read("uncapped").items() if v[1]}
    direct.update(("laderman", v[0]) for v in read("laderman") if v[1])
    old = direct | {(k, m) for _, _, k, m, *_ in read("isomorphisms")}
    assert len(old) == 31
    todo = sorted(
        (1 - d, n, m, k)
        for k, rows in read("automatic").items()
        for m, d, _, _, n, *_ in rows
        if (k, m) not in old
    )
    assert len(todo) == 2526 and sum(not row[0] for row in todo) == 416
    return sorted(old), todo


def run(times, inputs):
    old, todo = groups()
    hosts = {
        k: [list(map(int, l.split())) for l in encode(h).splitlines()]
        for k, h in variants()
    }
    bins = defaultdict(list)
    classes = {}
    for auto, n, m, k in [(-1, 0, m, k) for k, m in old] + todo:
        c = codes([a for i, a in enumerate(hosts[k]) if m >> i & 1])
        tag = tuple(sorted(tuple(profile(t)) for t in c))
        for prev, sig in bins[tag]:
            iso = match(sig, c)
            if iso:
                perm, slot = iso
                assert sorted(slot) == list(range(15))
                for i, t in enumerate(sig):
                    assert {
                        sum(1 << j for h, j in enumerate(slot) if x >> h & 1) for x in t
                    } == c[perm[i]]
                classes[prev]["copies"].append([k, m, auto, perm, slot])
                break
        else:
            bins[tag].append(((k, m), c))
            classes[k, m] = dict(host=k, mask=m, automatic=auto, n=n, copies=[])
    return list(classes.values())

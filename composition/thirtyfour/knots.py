"""Primal and dual witnesses on the saved orbit graph."""

from random import Random
from .common import get
from ..thirtythree.loops import word, closure, suff, mul


def run(times, inputs):
    d = get("knots")
    edges = d["cycles"]["edges"]
    assert len(edges) == 27825
    vs = sorted(set(sum(edges, [])))
    adj = {x: set() for x in vs}
    for i, j in edges:
        adj[i].add(j)
        adj[j].add(i)
    independent = d["independent"]
    groups = d["cliques"]
    rng = Random(341)
    # Local exchanges and ejection of a whole clique at once.
    for _ in range(400):
        g = [set(v) for v in groups]
        rng.shuffle(g)
        for block in sorted(g[:], key=len):
            dest = []
            for x in block:
                matches = [b for b in g if b is not block and b <= adj[x]]
                if not matches:
                    break
                dest.append(rng.choice(matches))
            else:
                g.remove(block)
                for x, b in zip(block, dest):
                    b.add(x)
        if len(g) < len(groups):
            groups = [sorted(t) for t in g]
        keep = set(independent)
        keep.difference_update(rng.sample(independent, 8))
        choices = [v for v in vs if not adj[v] & keep and v not in keep]
        rng.shuffle(choices)
        for i in sorted(choices, key=lambda x: len(adj[x].intersection(choices))):
            if not adj[i] & keep:
                keep.add(i)
        if len(keep) > len(independent):
            independent = sorted(keep)
    assert sorted(sum(groups, [])) == vs and all(
        set(g) - {v} <= adj[v] for g in groups for v in g
    )
    assert all(not set(independent) & adj[v] for v in independent)
    # Permit different legal suffixes per cyclic rotation. Retain all
    # collisions of the two trace families under unknown rotation.
    choices = []
    for k in range(5):
        sets = []
        for a in ("ggghh", "gghgh"):
            m = word(a[k:] + a[:k])
            sets.append(
                [(w, closure(mul(m, v))) for w, v in suff(4) if closure(mul(m, v)) % 2]
            )
        choices.append(sets)
    return dict(cliques=groups, independent=independent, rotations=choices)

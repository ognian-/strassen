"""Interleave three balanced split/join transactions around the failed permutation."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement

from ..fortythree.stock import earlier, s
from .common import get


def freeze(x):
    return tuple(map(freeze, x)) if isinstance(x, list) else x


def run(times, inputs):
    from plan29_input import hydrate_bridge_node

    p = s.prior
    binding, interfaces, t, nodes, initial, _, _, interface = p.old.prior.setup()
    bank = p.prior.Search(nodes, initial, interface)
    before = earlier("stock")["result"]["examples"]["two/2"][0]
    raw = [p.prior.fixed(hydrate_bridge_node(v)) for v in before["steps"]]
    history = get("stock")
    seq = [raw[i] for i in history["order"]]
    edits = set()
    for D, B, E, r in freeze(history["alternatives"]):
        split = p.split((D, B, E))
        for join in (r, *s.joins(B, E)):
            edits.add((split, join))
    menu = sorted(edits)

    def delta(j):
        q = Counter()
        for take, give in menu[j]:
            q.update(give)
            q.subtract(take)
        return q

    def key(q):
        return tuple(sorted((x, v) for x, v in q.items() if v))

    vectors = [delta(i) for i in range(len(menu))]
    lookup = {}
    for i, v in enumerate(vectors):
        lookup.setdefault(key(v), []).append(i)
    choices = []
    for i, j in combinations_with_replacement(range(len(menu)), 2):
        v = vectors[i].copy()
        v.update(vectors[j])
        for k in lookup.get(key(Counter({x: -y for x, y in v.items()})), []):
            if k >= j:
                choices.append((i, j, k))
    counts = Counter()

    def attempt(ids):
        @cache
        def visit(pos, states, live):
            counts["states"] += 1
            if pos == len(seq) and min(states) == 2:
                return ()
            options = []
            if pos < len(seq):
                options.append((-1, seq[pos]))
            for i, z in enumerate(states):
                if z < 2:
                    options.append((i, menu[ids[i]][z]))
            collision = False
            for i, (take, give) in options:
                if set(take) - live:
                    continue
                q = live - set(take)
                if len({s.column(v) for v in q.union(give)}) != len(q) + len(give):
                    counts["duplicate"] += 1
                    if i == -1:
                        collision = True
                    continue
                if collision:
                    counts["attempted_repair"] += 1
                nxt = list(states)
                if i >= 0:
                    nxt[i] += 1
                v = visit(pos + (i < 0), tuple(nxt), q.union(give))
                if v is not None:
                    return (i, *v)
            return None

        return visit(0, (0, 0, 0), frozenset(bank.live))

    wins = []
    for ids in choices:
        v = attempt(ids)
        if v:
            steps = []
            where = Counter()
            for i in v:
                steps.append(seq[where[i]] if i < 0 else menu[ids[i]][where[i]])
                where[i] += 1
            proof = bank.hydrate(steps)
            assert p.old.prior.selector(
                binding, interfaces, t, [hydrate_bridge_node(v) for v in proof["steps"]]
            )
            wins.append([ids, v])
    return dict(menu=menu, balanced=choices, counts=counts, winners=wins)

"""Reorder signed instructions with an inversion bound in the original calendar."""

import json
from collections import Counter
from functools import lru_cache
from heapq import heappop, heappush

from ..fiftysix import paidbase as b

s = b.s


class Node:
    __slots__ = ("depth", "fee", "parents", "state")

    def __init__(self, state, depth, fee, parents):
        self.state = state
        self.depth = depth
        self.fee = fee
        self.parents = parents


def best_base(end, w, locked):
    """Shortest retained length over the DAG of all cheapest histories."""
    stack, nodes = [end], set()
    while stack:
        u = stack.pop()
        if u not in nodes:
            nodes.add(u)
            stack.extend(x[0] for x in u.parents)
    paths = {}
    size = 0
    for v in sorted(nodes, key=lambda u: u.depth):
        D = {}
        paths[v] = D
        if not v.parents:
            D[None] = ((0, 0), None)
            continue

        def keep(key, cost, path, D=D):
            if key not in D or D[key][0] > cost:
                D[key] = (cost, path)

        for u, i, inversions in v.parents:
            assert u.depth + 1 == v.depth
            if i < 0:
                for a, (cost, path) in paths[u].items():
                    keep(a, cost, path)
                continue
            axis = 1 << s.axis(*s.label(*w[i][1:]))
            for a, ((price, z), path) in paths[u].items():
                c = (price, z + inversions)
                step = (path, i)
                if a is None:
                    keep(None, (price + 1, c[1]), step)
                if i in locked or i == 0 or u.state[0] != v.state[0]:
                    continue
                start, mark = a if a is not None else (u.state, 0)
                mark |= axis
                if mark == 7:
                    continue
                if v.state == start:
                    keep(None, c, step)
                else:
                    keep((start, mark), c, step)
        size += len(D)
    return paths[end][None], len(nodes), size


def optimize(params, w, width, locked=frozenset(), cap=1_000_000):
    live, _, T = params
    end = frozenset(s.history(*params, w)["terminal"])
    root = b.advance(T, 0, frozenset(live), ())
    L = [s.normalize(z) for z in w]
    codes = {t: i for i, t in enumerate(sorted({a[2:] for a in L}))}
    tag = [codes[a[2:]] for a in L]
    sign = [1 if a[1] == 2 else -1 for a in L]
    supply = Counter(zip(tag, sign, strict=True))
    count = 1
    memory = 1
    # In each pool the least undecided occurrence is i. A higher
    # selected bit marks an already executed occurrence inside the window.
    pool = {0: {(root, ()): Node(root, 0, 0, [])}}

    @lru_cache(40_000)
    def take(v, q):
        return b.take(T, v, q)

    for i in range(len(w)):
        nxt = {}

        pending = sorted(pool)

        def insert(bits, key, u, z, inversions, pool=pool, pending=pending):
            if bits not in pool:
                pool[bits] = {}
                heappush(pending, bits)
            P = pool[bits]
            fee = u.fee + int(z >= 0)
            if key not in P or P[key].fee > fee:
                P[key] = Node(key[0], u.depth + 1, fee, [])
            if P[key].fee == fee:
                P[key].parents.append((u, z, inversions))

        while pending:
            holes = heappop(pending)
            entries = pool.pop(holes)
            count += len(entries)
            if count > cap:
                return {"partial": i, "states": count}
            if holes & 1:
                assert holes >> 1 not in nxt
                nxt[holes >> 1] = entries
                continue
            earlier = Counter(
                (tag[i + j], sign[i + j]) for j in range(1, width + 1) if holes >> j & 1
            )
            for j in range(min(width + 1, len(w) - i)):
                if holes >> j & 1 or (not i and j):
                    continue
                z = i + j
                tag0 = tag[z]
                inc = sign[z]
                left = supply[tag0, 1] - earlier[tag0, 1] - int(inc == 1)
                right = supply[tag0, -1] - earlier[tag0, -1] - int(inc == -1)
                P = holes | (1 << j)
                inv = (holes >> j).bit_count()
                for (v, c), pre in entries.items():
                    a = dict(c)
                    old = a.get(tag0, 0)
                    if not j and i and i not in locked and -left <= old <= right:
                        insert(P, (v, c), pre, -1, 0)
                    new = old + inc
                    if not -left <= new <= right:
                        continue
                    u = take(v, tuple(w[z]))
                    if u is None:
                        continue
                    a[tag0] = new
                    if not new:
                        del a[tag0]
                    insert(P, (u, tuple(sorted(a.items()))), pre, z, inv)
        supply[tag[i], sign[i]] -= 1
        pool = nxt
        memory = max(memory, sum(map(len, pool.values())))
    chosen = pool[0][(16, end, ()), ()]
    fee = chosen.fee
    ((base_cost, inv), path), ancestors, states = best_base(chosen, w, locked)
    word = []
    while path:
        path, z = path
        word.append(z)
    word.reverse()
    assert len(set(word)) == len(word) == fee
    assert word[0] == 0 and set(word) >= set(locked)
    assert all(max(word[:i], default=-1) - a <= width for i, a in enumerate(word))
    v = b.retime(params, [w[i] for i in word])
    assert not s.ledger(v)
    assert inv == sum(x > y for i, y in enumerate(word) for x in word[:i])
    plan = b.planar(params, v, {j for j, i in enumerate(word) if i in locked})
    assert plan["base"] * 2 == base_cost
    return {
        "dag": [ancestors, states],
        "inversions": inv,
        "states": count,
        "peak": memory,
        "joins": fee // 2,
        "word": word,
        "base": plan,
        "locked": len(locked),
    }


def replay(params, w, entry):
    indices = entry["word"]
    trial = b.retime(params, [w[i] for i in indices])
    assert not s.ledger(trial)
    assert json.dumps(b.planar(params, trial), sort_keys=True) == json.dumps(
        entry["base"], sort_keys=True
    )
    removed = {j for a, z in entry["base"]["hide"] for j in range(a, z)}
    base = [t for j, t in enumerate(trial) if j not in removed]
    assert b.charge(base) == 0
    assert s.history(*params, base)["terminal"] == s.history(*params, trial)["terminal"]
    return base


def record(params, w, profiles):
    rows = []
    samples = []
    last = None
    for width, A in sorted(profiles.items()):
        joins = A["joins"]
        base = A["base"]["base"]
        inv = A["inversions"]
        z = A["word"]
        bound = max(max(z[:j], default=-1) - a for j, a in enumerate(z))
        score = (joins, base, inv)
        if last:
            assert score <= last
        if score != last:
            replay(params, w, A)
            samples.append([width, z, A["base"]])
        rows.append(
            [width, joins, base, inv, max(bound, 0), A["states"], A["peak"], *A["dag"]]
        )
        last = score
    one = profiles[1]["word"]
    v = sorted(one)
    i = v.index(690)
    v[i], v[i + 1] = v[i + 1], v[i]
    assert v == one and one[i] == 691
    old = b.retime(params, [w[j] for j in sorted(one)])
    new = b.retime(params, [w[j] for j in one])
    prior = b.planar(params, old)
    assert prior["base"] == 170
    current = profiles[1]["base"]
    (added,) = set(map(tuple, current["hide"])) - set(map(tuple, prior["hide"]))
    a, z = added
    assert z - a == 14
    slots = s.history(*params, new)["slots"]
    assert slots[a] == slots[z]
    checks = s.history(*params, old)["slots"]
    assert checks[a] != checks[z]
    return {
        "results": rows,
        "witnesses": samples,
        "pivot": {
            "pair": [i, i + 1],
            "inserted": added,
            "tape": one[a:z],
            "calendar": [r[0] for r in new[a:z]],
            "axes": sorted({s.axis(*s.label(*r[1:])) for r in new[a:z]}),
            "discrepancies": [
                len(set(checks[a][j]) ^ set(checks[z][j])) for j in (1, 2)
            ],
            "charge": current["charge"],
        },
    }


SPANS = (0, 1, 2, 3, 4, 5, 6, 7, 9, 12, 16, 17, 18, 19, 20, 21, 22, 24)


def run(times, inputs):
    par, w, _, _ = b.instance()
    return record(par, w, {n: optimize(par, w, n) for n in SPANS})

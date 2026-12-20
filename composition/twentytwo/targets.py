"""Rewire a conditional third-row code, transport the actual tree and test its signed subforms."""

import json
from itertools import combinations
from random import Random
from time import perf_counter

from ..geometry import basis, indices
from ..lift import coefficients
from ..nineteen import trees as linear
from ..parsimony import clades
from ..recovery import SHAPE, TARGET
from ..six.steiner import normalize
from ..twenty import trees as rank
from .boxes import program_atoms


def relabel(p, word):
    return sum(1 << p[i] for i in indices(word))


def rename(p, tree):
    return p[tree] if isinstance(tree, int) else tuple(rename(p, t) for t in tree)


def linear_wire(delta, code):
    """Expand the whole octet-even space, including nontarget vectors."""
    v = 0
    for bit in (0, 1):
        ids = [i for i in range(16) if (delta >> i & 1) == bit]
        for j in ids[1:]:
            if j != 15:
                if code & 1:
                    v ^= (1 << j) | (1 << ids[0])
                code >>= 1
    assert code == 0
    return v


def transfer(delta, p):
    def column(i):
        moved = relabel(p, linear_wire(delta, 1 << i))
        return linear.encode(0, normalize(16, relabel(p, delta)), normalize(16, moved))
    cols = [column(i) for i in range(13)]
    assert len(basis(cols)) == 13
    return cols


def recode(cols, message):
    out = 0
    for i in indices(message):
        out ^= cols[i]
    return out


def move_tree(tree, targets, edges):
    """Replay the half-root sign vector with exact doubled coefficients."""
    linear.verify(tree, targets, edges)
    live = {0: (1,)*16}
    todo, moves = list(edges), []
    clade = clades(tree)[:-1]
    while todo:
        edge = next((x, y) for x, y in todo if (x in live) != (y in live))
        todo.remove(edge)
        x, y = edge if edge[0] in live else edge[::-1]
        m = next(s for s in clade if (x & s in (0, s)) and normalize(16, x ^ s) == y)
        add = 2 if x & m else -2
        q = tuple(v + add*(m >> i & 1) for i, v in enumerate(live[x]))
        neg = q[-1]
        live[y] = tuple(neg * a for a in q)
        assert live[y] == tuple(1-2*(y >> i & 1) for i in range(16))
        moves.append((x, y, m, add//2, neg))
    assert set(targets) <= set(live)
    return moves


def canonical(form):
    return tuple(form) if next(x for x in form if x) > 0 else tuple(-x for x in form)


def candidates(rows):
    for form in rows:
        support = [i for i, x in enumerate(form) if x]
        for n in range(2, len(support)+1):
            for ids in combinations(support, n):
                yield canonical(tuple(x if j in ids else 0 for j, x in enumerate(form)))


def stage(rows, proposals):
    """One optional paid form, with free signs and fanout, repeated outputs identified."""
    demands = sorted(set(map(canonical, rows)))
    uses = []
    baseline = sum(sum(map(abs, r))-1 for r in demands)
    for proposal in sorted(set(proposals)):
        pos = [i for i, x in enumerate(proposal) if x]
        if len(pos) < 2:
            continue
        consumers = []
        for j, r in enumerate(demands):
            sign = r[pos[0]]
            if sign and all(r[i] == sign * proposal[i] for i in pos):
                consumers.append((j, sign))
        saving = (len(pos)-1)*(len(consumers)-1)
        if saving > 0:
            uses.append((saving, proposal, consumers))
    gain, q, addresses = max(uses, default=(0, (0,)*9, []))
    # Materialize each wire by one copy followed by signed additions.
    price = 0
    def add(terms):
        nonlocal price
        price += len(terms)-1
        return tuple(map(sum, zip(*terms, strict=True)))
    def single(i, x):
        return tuple(x*int(i == j) for j in range(9))
    if gain:
        q = add([single(i, x) for i, x in enumerate(q) if x])
    rebuilt = []
    for j, r in enumerate(demands):
        sign = dict(addresses).get(j)
        atoms = [single(i, x) for i, x in enumerate(r) if x and not (sign and q[i])]
        if sign:
            atoms.append(tuple(sign*x for x in q))
        rebuilt.append(add(atoms))
    assert price == baseline-gain and rebuilt == demands
    return [baseline, gain, q, addresses]


def run(times, inputs):
    archive = inputs.parent
    program = json.loads((archive/"campaign21"/"compiler.json").read_text())["program"]
    host = program_atoms(program)
    stages = list(zip(*host, strict=True))[:2]
    oracle = [stage(r, candidates(r)) for r in stages]
    prior = json.loads((archive/"campaign20"/"trees.json").read_text())["records"]
    rng = Random(2216)
    data = []
    for (h, x, y, tree), record in zip(rank.cases(), prior, strict=True):
        assert (h, x, y) == (record["shape"], record["x"], record["y"])
        z = record["third"]
        edges = list(map(tuple, record["edges"]))
        move_tree(tree, (x, y, z), edges)
        for p in (tuple(reversed(range(16))), tuple(rng.sample(range(16), 16))):
            signs = rng.randrange(1 << 16)
            def perm(v):
                return normalize(16, relabel(p, v))
            def action(v):
                return normalize(16, relabel(p, v) ^ signs)
            def undo(v):
                return normalize(16, sum((((v ^ signs) >> p[i]) & 1) << i for i in range(16)))
            a, b = action(x), action(y)
            cols = transfer(x ^ y, p)
            table, weights, normalized = [], 0, 0
            start = perf_counter()
            for k in range(2450):
                v = rank.decode(x, y, k)
                w = action(v)
                raw = relabel(p, v) ^ signs
                flip = raw >> 15
                assert w ^ (65535 if flip else 0) == raw and undo(w) == v
                assert action(v ^ 65535) == w
                newer = rank.encode(a, b, w)
                assert rank.decode(a, b, newer) == w and rank.encode(x, y, v) == k
                table.append(newer)
                normalized += flip
            times["rank_checked"] = times.get("rank_checked", 0) + perf_counter()-start
            assert len(set(table)) == 2450
            start = perf_counter()
            for k, newer in enumerate(table):
                v, w = rank.decode(x, y, k), rank.decode(a, b, newer)
                r = linear.encode(x, y, v)
                s = recode(cols, r)
                assert s == linear.encode(a, b, w) and linear.decode(a, b, s) == w
                assert linear.decode(x, y, r) == v and linear_wire(x ^ y, r) == x ^ v
                weights += max(0, r.bit_count()-1)
            times["linear_checked"] = times.get("linear_checked", 0) + perf_counter()-start
            affine = [table[1 << j] ^ table[0] for j in range(12)]
            fail = next(([k, out, table[0] ^ recode(affine, k)] for k, out in enumerate(table)
                         if table[0] ^ recode(affine, k) != out), None)
            # Signed actions take the physical inputs to a signed root. Recenter
            # by this root before applying the ordinary clade legality check.
            t = rename(p, tree)
            path = move_tree(t, [action(v) ^ action(0) for v in (x, y, z)],
                             [(perm(u), perm(v)) for u, v in edges])
            def propose(masks):
                return {canonical(tuple((1-2*(signs >> j & 1)) * (m >> j & 1) for j in range(9)))
                        for m in masks if (m & 511).bit_count() >= 2}
            used = propose(r[2] for r in path)
            all_clades = propose(clades(t))
            actions = [stage(r, used) for r in stages]
            whole = [stage(r, all_clades) for r in stages]
            assert all(a[1] <= b[1] <= c[1] for a, b, c in zip(actions, whole, oracle))
            assert coefficients(SHAPE, host) == TARGET
            data.append(dict(shape=h, x=x, y=y, z=z, perm=p, signs=signs, changed=sum(
                k != w for k, w in enumerate(table)), flipped=normalized, first_nonaffine=fail,
                columns=cols, xor=weights, tree=path, used=actions, all=whole))
    return dict(records=data, optimum=oracle)

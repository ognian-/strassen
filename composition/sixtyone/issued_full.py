"""Extension beyond eight compulsory Hamilton lifts via the residual pair kernels."""

import argparse
import json
from itertools import combinations, pairwise
from pathlib import Path
from random import Random

from composition.sixty.glue import edge
from composition.sixty.sphere import (
    image,
    lift_walk,
    order,
    reduced,
    signals,
    signature,
    sphere,
    transform,
)

from .issued_outer import inspect
from .issued_walks import complete, fixed, xors


def constraints(adj, z, cycles, wires, W):
    com = order(signals(cycles, z))
    F, _, T, _ = com
    P = [{edge(i, j) for i, j in pairwise(q + q[:1])} for q in W]
    top = [sum((x in p) << j for j, p in enumerate(P)) for x in wires]
    V = [image(F0, top) for F0, _ in sorted(F.values(), key=lambda z: z[1])]
    K = []
    for i, j in combinations(range(15), 2):
        m = {}
        ker = []
        for t in reduced(T[i] + T[j]).values():
            q = image(t, V)
            while q:
                k = q.bit_length()
                if k not in m:
                    m[k] = (q, t)
                    break
                x, y = m[k]
                q ^= x
                t ^= y
            else:
                ker.append(t)
        assert len(ker) <= 16 - len(W)
        K.append(reduced(ker))
    return F, K, top


def universe(K, seed=610, bits=8):
    rng = Random(seed)
    out = []
    sizes = []
    history = []

    def visit(k):
        if k == 71:
            return True
        if len(history) >= 2000:
            return False

        avoid = set()
        for S in K:
            if k not in S:
                continue
            bad = [image(S[k] ^ (1 << k), out)]
            for j, q in S.items():
                if j >= k:
                    continue
                a = image(q, out)
                bad.extend([y ^ a for y in bad])
            avoid.update(bad)
        sizes.append((1 << bits) - len(avoid))
        history.append(k)
        choices = sorted(set(range(1 << bits)) - avoid)
        rng.shuffle(choices)
        for t in choices:
            out.append(t)
            if visit(k + 1):
                return True
            out.pop()
        sizes.pop()

    if not visit(0):
        return [], []
    return out, sizes


def terms():
    adj, _, _, _, D, tree, wires, cycles, z = sphere()
    W = fixed(adj, D, z) + fixed(adj, D, z, inspect(adj, D, z)[0][14])
    F, K, top = constraints(adj, z, cycles, wires, W)
    return F, K, top, W, adj, D, tree, wires, z


def edge_table(adj, tree, wires, values):
    t = {edge(i, j): k for k, (i, j) in enumerate(sorted(set(tree) | set(wires)))}
    root = 15
    queue = [root]
    seen = {root: None}
    for i in queue:
        for j in sorted(adj[i]):
            if j not in seen and edge(i, j) in tree:
                seen[j] = i
                queue.append(j)
    assert len(queue) == 98
    rows = []
    for b in range(16):
        W = {x for x, v in zip(wires, values, strict=True) if v >> b & 1}
        for i in reversed(queue[1:]):
            if sum(i in e for e in W) % 2:
                W.add(edge(i, seen[i]))
        rows.append(sum(1 << t[e] for e in W))
    C = [0]
    for row in rows:
        C.extend([x ^ row for x in C])
    return C, sorted(t)


def prices(C, E):
    # Number of nonempty connected components via bit masks on the 98 vertices.
    sets = [{i, j} for i, j in E]

    def cost(k):
        x = C[k]
        seen = {}
        cnt = 0
        while x:
            m = x & -x
            y, z = sets[m.bit_length() - 1]
            u = seen.get(y)
            v = seen.get(z)
            if u is None and v is None:
                seen[y] = seen[z] = {y, z}
                cnt += 1
            elif v is None:
                seen[z] = u
                u.add(z)
            elif u is None:
                seen[y] = v
                v.add(y)
            elif u is not v:
                u.update(v)
                for i in v:
                    seen[i] = u
                cnt -= 1
            x ^= m
        return C[k].bit_count() + 5 * (cnt - 1)

    return cost


def basis(C, key, retain, n=8):
    basis = []
    bank = {}
    for k in sorted(range(1 << n if retain else 1, len(C)), key=key):
        x = k >> n if retain else k
        while x:
            t = x.bit_length()
            if t not in bank:
                bank[t] = x
                basis.append(k)
                break
            x ^= bank[t]
        if len(bank) == (16 - n if retain else 16):
            break
    return basis


def panel(W, seed=617, bottom=None):
    adj, _, _, _, D, tree, wires, cyc, z = sphere()
    F, K, top = constraints(adj, z, cyc, wires, W)
    n = len(W)
    sizes = []
    if bottom is None:
        bottom, sizes = universe(K, seed, 16 - n)
    assert len(bottom) == 71
    values = [
        t + (1 << n) * image(transform(F, 1 << i), bottom) for i, t in enumerate(top)
    ]
    C, E = edge_table(adj, tree, wires, values)
    for k, y in enumerate(W):
        assert C[1 << k] == sum(
            1 << E.index(edge(i, j)) for i, j in pairwise(y + y[:1])
        )
    key = prices(C, E)
    from functools import cache

    cost = cache(key)

    def weight(x):
        return C[x].bit_count()

    def inspect(U, retain):
        Y = ([1 << i for i in range(n)] if retain else []) + U
        Y.append(xors(Y))
        assert complete(Y, 16)
        paths = [
            (
                W[i]
                if i < n and retain
                else lift_walk(
                    adj, tree, wires, [(k & v).bit_count() % 2 for v in values]
                )
            )
            for i, k in enumerate(Y)
        ]
        for p, k in zip(paths, Y, strict=True):
            assert (
                min(p) >= 15
                and xors(1 << E.index(edge(i, j)) for i, j in pairwise(p + p[:1]))
                == C[k]
            )
        seq = [signature(y, D) for y in paths]
        for i, j in combinations(range(15), 2):
            assert complete([y & (z[i] | z[j]) for y in seq], 14 if j in adj[i] else 16)
        return {
            "labels": Y,
            "odd": sum(map(weight, Y)),
            "total": sum(map(len, paths)),
            "paths": paths,
        }

    free = basis(C, weight, False)
    keep = basis(C, weight, True, n)
    H = inspect(keep, True)
    G = inspect(free, False)
    for k in sorted(range(1 << n, len(C)), key=weight)[:512]:
        cost(k)

    def score(k):
        return cost(k) if weight(k) <= 54 else 100 + weight(k)

    choose = basis(C, score, True, n)
    for _ in range(4):
        parity = xors(choose) ^ ((1 << n) - 1)
        data = [
            (score(k) + score(k ^ v ^ parity) - score(v) - score(parity), i, k)
            for i, v in enumerate(choose)
            for k in range(v & -(1 << n), (v | ((1 << n) - 1)) + 1)
        ]
        d, i, k = min(data)
        if d >= 0:
            break
        choose[i] = k
    trial = inspect(choose, True)
    return {"ranks": sizes, "base": bottom, "free": G, "fixed": H, "improved": trial}


def run():
    from .issued_last import lift, longer

    W = longer()
    _, _, _, _, adj, D, _, _, z = terms()
    H = inspect(adj, D, z)[0]
    return {
        "chronological": panel(W),
        "other eleventh": panel(W[:10] + [lift(adj, H[4], 471)]),
        "eight": panel(W[:8]),
    }


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    cmd.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")

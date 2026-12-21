"""Joint destination obstruction and overlapping fibre certificates."""

import json
from collections import Counter, defaultdict
from functools import lru_cache, reduce
from itertools import combinations
from operator import or_
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..nine.matrix import build
from ..twentyseven import union as prev
from ..twentysix import union as old
from .common import HERE, XXV, get

bits = prev.positions


def units(row):
    w = old.decode(row["clique"])
    special = {y: (u.bit_count(), z) for y, z, u in row["extra"]}
    return {y: special.get(y, (k, -1)) for y, k in zip(w[::2], w[1::2])}


def inputs_(roots, menus):
    lines = [old.arguments()[1], str(len(menus))]
    for j in menus:
        blocks = units(roots[j])
        lines.append(f"{j} {len(blocks)}")
        lines.extend(f"{y} {k} {z}" for y, (k, z) in blocks.items())
    return "\n".join(lines) + "\n"


@lru_cache(maxsize=131072)
def fits(cap, g):
    # A vertex i with neighbors contained in the neighbors of j
    # can use j's color. Apply only while both vertices survive.
    active = (1 << len(g)) - 1
    for i, v in enumerate(g):
        if any(not v & active & ~g[j] for j in bits(active ^ (1 << i))):
            active ^= 1 << i

    def rec(mask, used):
        if not mask:
            return True

        def key(i):
            return sum(bool(g[i] & v) for v in used), (g[i] & mask).bit_count()

        i = max(bits(mask), key=key)
        rest = mask ^ (1 << i)
        if any(
            not v & g[i] and rec(rest, (*used[:j], v | (1 << i), *used[j + 1 :]))
            for j, v in enumerate(used)
        ):
            return True
        return len(used) < cap and rec(rest, (*used, 1 << i))

    return rec(active, ())


def veto(cap, g, k):
    assert fits(cap, g)
    # Force all arriving pair members into one additional vertex.
    # Singletons at this mask still have to fit in the same budget.
    off = 12 * k
    out = [0] * 12
    for i, u in enumerate(g[off : off + 12]):
        for j in range(i):
            if u >> (off + j) & 1:
                continue
            links = u | g[off + j]
            v = (*[z | (((links >> l) & 1) << len(g)) for l, z in enumerate(g)], links)
            if not fits(cap, v):
                out[i] |= 1 << j
                out[j] |= 1 << i
    return tuple(out)


def lower(data, row, control):
    blocks = units(row)
    owner = {m: y for y, (_, z) in blocks.items() for m in (y, z) if m != -1}
    core = {}
    vetoes = {}
    resource = {}
    for line in data:
        if line == "-1":
            break
        x, n, *v = map(int, line.split())
        cand, g = v[:n], tuple(v[n:])
        parents = tuple(dict.fromkeys(owner[m] for m in cand))
        cap = sum(blocks[p][0] for p in parents)
        assert len(g) == 12 * (n + int(x not in owner))
        k = cand.index(x) if x in owner else n
        if x in owner:
            assert len(parents) == 1 and n <= 2
            core[x] = cap, g, k * 12
        z = veto(cap, g, k)
        if any(z):
            vetoes[x] = z
            resource[x] = parents
    clash = {}
    for line in data:
        if line == "-1":
            break
        x, s = line.split(" ", 1)
        if int(x) in vetoes:
            clash[int(x)] = sum(int(u) << (64 * i) for i, u in enumerate(s.split()))
    assert set(core) == set(owner)
    propagated = defaultdict(list)
    for x in vetoes:
        y = x
        while True:
            if y in owner:
                propagated[y].append(x)
            if not y:
                break
            y = (y - 1) & x

    direct = combined = total = 0
    proofs = set()
    sample = []
    for y, images in propagated.items():
        cap, base, offset = core[y]

        def possible(indices, cap=cap, base=base, offset=offset):
            graph = list(base)
            for x in indices:
                for i, v in enumerate(vetoes[x]):
                    graph[offset + i] |= v << offset
            return fits(cap, tuple(graph))

        total += len(images)
        if possible(images):
            continue
        single = []
        viable = []
        for x in images:
            if possible([x]):
                viable.append(x)
            else:
                proofs.add((y, (x,)))
                single.append(x)
        direct += bool(single)
        if possible(viable):
            continue
        combined += 1
        for reverse in [False, True]:
            src = viable[:]
            for x in sorted(viable, reverse=reverse):
                test = [v for v in src if v != x]
                if not possible(test):
                    src = test
            proofs.add((y, tuple(src)))
            if len(sample) < 4:
                sample.append((y, src))
    initial = [(y, (x,)) for x, y, *_ in control["disjoint"]]
    assert set(initial) <= proofs

    def costs(y, images):
        return {owner[y]} | {z for x in images for z in resource[x]}, [
            x for x in images if x not in owner
        ]

    def pack(seq):
        spent = set()
        held = 0
        out = []
        for y, imgs in seq:
            pay, external = costs(y, imgs)
            if spent & pay or any(held & ~clash[x] for x in external):
                continue
            spent.update(pay)
            for x in external:
                held |= 1 << x
            out.append((y, imgs, sorted(pay)))
        return out

    def key(proof):
        a, b = costs(*proof)
        return len(a), len(b), proof

    rest = sorted(proofs, key=key)
    best = max((pack(seq) for seq in (initial + rest, rest, sorted(proofs))), key=len)
    assert len(best) >= len(initial) == 174
    paysets = [costs(*z)[0] for z in proofs]
    hitting = {u for y, xs in proofs for x in xs for u in resource[x]}
    for u in sorted(hitting):
        if all((e - {u}) & hitting for e in paysets if u in e):
            hitting.remove(u)
    assert all(e & hitting for e in paysets)
    return {
        "cover": sorted(hitting),
        "blocks": len(blocks),
        "destinations": len(vetoes),
        "images": total,
        "ancestors": len(propagated),
        "single": direct,
        "joint": combined,
        "sample": sample,
        "claims": len(proofs),
        "packed": best,
    }


@lru_cache(maxsize=256)
def maximal(bad):
    ms = [0]
    for i, adj in enumerate(bad):
        assert not adj >> i & 1
        ms += [s | 1 << i for s in ms if not s & adj]
    out = []
    for s in reversed(ms):
        if all(s & ~v for v in out):
            out.append(s)
    return tuple(sorted(out))


def fields(rules):
    votes = []
    for a, b in rules:
        assert not a & b
        votes.append(
            tuple(
                sum(1 << j for j in range(12) if z >> (2 * j + d) & 1)
                for d in range(2)
                for z in (a, b)
            )
        )
    return votes


def cover(t, rules):
    votes = fields(rules)
    accum = {r: [0] * 4 for r in sorted(set(t), reverse=True)}
    for m, r in enumerate(t):
        assert r | m == r and t[r] == r
        for d in range(4):
            accum[r][d] |= votes[m][d]
        assert all(t[m | 1 << j] == t[r | 1 << j] for j in range(14))
    states = {}
    conflict = {}
    for r, f in accum.items():
        bad = [0] * 12
        for d in range(4):
            for i in bits(f[d]):
                bad[i] |= f[d ^ 1]
        for j in range(14):
            z = t[r | 1 << j]
            if z != r:
                bad = [x | y for x, y in zip(bad, conflict[z])]
        conflict[r] = bad
        states[r] = maximal(tuple(bad))
    return states


def restricted(states, t):
    hard = []
    floor = 0
    witnesses = []
    for r, a in states.items():
        k = next(
            n
            for n in range(1, len(a) + 1)
            if any(reduce(or_, s) == 4095 for s in combinations(a, n))
        )
        floor += k
        if k < len(a):
            assert k == 2 and a == (260, 3327, 3835)
            hard.append(r)
    for r in hard:
        found = next(
            (m, j)
            for m, a in states.items()
            if a == (256, 512, 3327)
            for j in range(14)
            if t[m | 1 << j] == r
        )
        witnesses.append((r, *found))
    assert len({m for r, m, j in witnesses}) == len(hard)
    return floor, witnesses


def augment(t, states, rules, improve=True, extend=None):
    """Absorb one group at a time, replaying all extra histories under each insertion."""
    votes = fields(rules)
    fibres = defaultdict(list)
    for m, r in enumerate(t):
        fibres[r].append(m)
    individual = cover(list(range(len(t))), rules) if improve else {}
    held = {}
    say = {}

    def ask(m, g):
        a, b, c, d = votes[m]
        return bool(a & g) | bool(b & g) << 1 | bool(c & g) << 2 | bool(d & g) << 3

    for r, gs in states.items():
        assert reduce(or_, gs) == 4095
        for s in gs:
            held[r, s] = {m: s for m in fibres[r]}
            say[r, s] = reduce(or_, (ask(m, s) for m in fibres[r]))
    steps = {}
    move = {}
    for r, s in held:
        steps[r, s] = tuple(
            (z, next(g for g in states[z] if not s & ~g))
            for z in (t[r | 1 << i] for i in range(14))
        )

    def target(k):
        while k in move:
            k = move[k]
        return k

    candidates = 0
    partial = 0
    for r, groups in sorted(states.items()):
        if not improve:
            break
        for i in groups:
            for j in groups:
                if i == j or (r, i) in move or (r, j) in move:
                    continue
                candidates += 1
                if any(
                    all((v | held[r, j][m]) & ~a for a in individual[m])
                    for m, v in held[r, i].items()
                ):
                    continue
                pending = [((r, j), m, v) for m, v in held[r, i].items()]
                added = {}
                more = {}
                success = True
                while pending:
                    k, m, v = pending.pop()
                    if k == (r, i):
                        k = (r, j)
                    v &= ~(held[k].get(m, 0) | added.get((k, m), 0))
                    if not v:
                        continue
                    out = more.get(k, say[k]) | ask(m, v)
                    if out & (out >> 1) & 5:
                        success = False
                        break
                    more[k] = out
                    added[k, m] = added.get((k, m), 0) | v
                    for b, dest in enumerate(steps[k]):
                        y = m | 1 << b
                        if y != m:
                            pending.append((target(dest), y, v))
                if not success:
                    continue
                partial += sum(k[0] != r for k, m in added)
                for (k, m), v in added.items():
                    held[k][m] |= v
                say.update(more)
                move[r, i] = r, j
                del held[r, i]
    if extend is not None:
        extend(held, steps, target, say, ask)
    # Check every insertion and reset and every vote in the resulting machine.
    extra = 0
    for k, f in held.items():
        r, s = k
        for m, v in f.items():
            assert t[m] == r and not s & ~v
            assert not ask(m, v) & ~say[k] and not say[k] & (say[k] >> 1) & 5
            for b, dest in enumerate(steps[k]):
                assert not v & ~held[target(dest)][m | 1 << b]
            assert reduce(or_, (held[target((r, a))][m] for a in states[r])) == 4095
            extra += v.bit_count() - s.bit_count()
    return {
        "candidates": candidates,
        "partial": partial,
        "extra": extra,
        "moves": [(*k, v[1]) for k, v in move.items()],
        "states": len(held),
        "steps": 26 * len(held),
    }


def run(times, inputs):
    started = perf_counter()
    roots = get("union", XXV)["rows"]
    prev_data = get("union")
    menus = [7, 11]
    fits.cache_clear()
    with TemporaryDirectory() as d:
        raw = check_output(
            [build(d, "union", HERE)], input=inputs_(roots, menus), text=True
        )
    times["graphs"] = perf_counter() - started
    started = perf_counter()
    data = iter(raw.splitlines())
    rows = [
        {"menu": i, "lower": row["lower"], "upper": row["upper"]}
        for i, row in enumerate(prev_data["rows"])
    ]
    for j in menus:
        assert int(next(data)) == j
        results = [list(map(int, next(data).split())) for _ in range(128)]
        winner = list(map(int, next(data).split()))
        rules = [tuple(map(int, next(data).split())) for _ in range(16384)]
        p = lower(data, roots[j], prev_data["rows"][j])
        t, _ = old.partition(roots[j])
        states = cover(t, rules)
        floor, pairs = restricted(states, t)
        full = sum(map(len, states.values()))
        assert floor + len(pairs) == full
        cert = augment(t, states, rules)
        assert len(cert["moves"]) + cert["states"] == full
        other = None
        if winner != t:
            groups = cover(winner, rules)
            assert sum(map(len, groups.values())) == min(x[0] for x in results)
            other = augment(winner, groups, rules)
        size = min(cert["states"], other["states"] if other else full)
        rows[j].update(
            upper=size,
            lower=roots[j]["lower"] + len(p["packed"]),
            joint=p,
            cover={
                "full": full,
                "local": floor,
                "forced": pairs,
                "histogram": sorted(Counter(states.values()).items()),
                "extra": sum(
                    sum(v.bit_count() for v in states[r]) - 12 for r in states
                ),
                "trials": results,
                "first": min(range(len(results)), key=lambda i: results[i][0]),
                "partial": cert,
                "alternate": other,
            },
        )
        assert rows[j]["lower"] <= size < prev_data["rows"][j]["upper"]
    assert next(data, None) is None
    times["joint"] = perf_counter() - started
    started = perf_counter()
    assert json.loads(json.dumps(prev.run({}, inputs))) == prev_data
    times["XXVII"] = perf_counter() - started
    return {
        "rows": rows,
        "old": prev_data["bounds"],
        "bounds": [sum(r[k] for r in rows) for k in ("lower", "upper")],
    }

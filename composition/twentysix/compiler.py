"""Schedule tied arithmetic winners by reversing last uses."""

from collections import Counter
from ..twentyfive.compiler import (
    blocks,
    partial,
    compile_pair,
    schedule,
    verify,
    live,
    library,
    p,
)
from .common import get, XXIV


def lifetimes(plan):
    end = {}
    ops = plan["ops"]
    for i, (_, a, b) in enumerate(ops, 19):
        end[abs(a)] = end[abs(b)] = i
    for v in plan["outputs"]:
        end[abs(v)] = 19 + len(ops)
    spans = [v - max(18, k) for k, v in end.items()]
    return [
        sum(spans),
        max(spans),
        sum(v * v for v in spans),
        sum(u < 0 for _, a, b in ops for u in (a, b)),
    ]


def optimize(plan, best, limit=3000):
    ops = plan["ops"]
    child = [0] * 19
    users = [0] * (19 + len(ops))
    for j, (_, a, b) in enumerate(ops, 19):
        child.append((1 << abs(a)) | (1 << abs(b)))
        for v in (a, b):
            users[abs(v)] |= 1 << j
    lower = max(sum(bool(u) for u in users[1:19]), len(set(map(abs, plan["outputs"]))))
    start = sum(1 << j for j in set(map(abs, plan["outputs"])))
    pending = ((1 << len(ops)) - 1) << 19
    assert lower <= best["peak"]
    trials = []
    for cap in range(lower, best["peak"]):
        seen = set()

        def visit(left, front):
            if not left:
                return []
            if left in seen:
                return None
            if len(seen) >= limit:
                raise OverflowError
            seen.add(left)
            x = front & left
            choices = []
            while x:
                bit = x & -x
                x -= bit
                i = bit.bit_length() - 1
                if users[i] & left:
                    continue
                t = (front ^ bit) | child[i]
                if t.bit_count() <= cap:
                    choices.append((t.bit_count(), -i, t))
            for _, neg, t in sorted(choices):
                r = visit(left ^ (1 << -neg), t)
                if r is not None:
                    return r + [-neg]
            return None

        try:
            seq = visit(pending, start)
        except OverflowError:
            trials.append([cap, len(seen), "limit"])
            continue
        trials.append([cap, len(seen), "yes" if seq else "no"])
        if seq is None:
            lower = cap + 1
            continue
        index = dict(zip(seq, range(19, 19 + len(ops))))

        def rename(v):
            return (1 if v >= 0 else -1) * index.get(abs(v), abs(v))

        alt = dict(
            plan,
            ops=[[op, rename(a), rename(b)] for j in seq for op, a, b in [ops[j - 19]]],
            outputs=list(map(rename, plan["outputs"])),
        )
        alt["peak"] = live(alt)
        assert lower <= alt["peak"] <= cap
        verify(alt)
        return [lower, alt["peak"], trials, seq]
    return [lower, best["peak"], trials, []]


def run(times, inputs):
    panel = get("compiler")
    lib = list(blocks())

    def make(m, i, j, k):
        x = partial(i, lib[i][1], (m ^ (lib[i][0] & lib[j][0])) | k)
        y = partial(j, lib[j][1], m ^ k)
        return compile_pair(x, y, m)

    winners = {(m, rate): bill for m, rate, bill, *_ in panel["ties"]}
    results = []
    features = []
    for pos, (m, i, j, k, h, a, n, r, l, *v) in enumerate(panel["records"]):
        plan, _ = make(m, i, j, k)
        assert [plan["products"], plan["adds"], plan["peak"]] == [n, r, v[0]]
        features.append(lifetimes(plan))
        if any(rate * n + r == winners[m, rate] for rate in (1, 32)):
            best, u = schedule(plan)
            assert v == u
            results.append([pos, *optimize(plan, best)])
    hosts, _ = library()
    options = get("steering", XXIV)["menu"]
    extras = []
    for h, m, idx, axis, rows in panel["hosts"]:
        core = p.targets(hosts[h], 1 << idx, [], [])[0]
        part = []
        for (i, j, k), (_, _, _, n, r, l, *v) in zip(
            options[str(m)], rows, strict=True
        ):
            _, z = make(m, i, j, k)
            t, _ = compile_pair(core, z, m | 1 << idx)
            assert [t["products"], t["adds"], t["peak"]] == [n, r, v[0]]
            part.append(lifetimes(t))
        extras.append(part)
    return dict(
        records=results,
        features=features,
        hosts=extras,
        bounds=sorted(Counter((a, b) for _, a, b, *_ in results).items()),
    )

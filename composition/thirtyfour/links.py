"""Physical release, dead corners and reversible schedule edits."""

from itertools import combinations, permutations
from functools import cache
from ..thirtytwo.walsh import w
from ..thirtythree.links import assess, periodic
from .common import get, past


def run(times, inputs):
    result = []
    examples = list(w.examples())
    for item, arch in zip(get("links")["walsh"], past(32, "walsh")):
        r = examples[item["id"]]
        ops = r["ops"][:2] + item["sample"][2] + r["ops"][8:]
        p = w.x.Program(16)
        p.ops = ops
        p.outputs = r["outputs"]
        p.check()
        charges = [
            w.charge.old.prev.program(dict(r, ops=ops, ledger=p.ledger()), k, False)
            for k in (0, 8)
        ]
        full = {i: {abs(x) for x in t[:2] if x} for i, t in enumerate(ops, 17)}
        ends = set(map(abs, p.outputs))

        def local(free):
            keys = set(range(17, 25)) | set(free)
            need = (
                ends | set().union(*(v for i, v in full.items() if i not in keys))
            ) & (keys | set(range(1, 17)))
            return {i: ops[i - 17][:2] for i in sorted(keys)}, need

        def loads(path):
            live = set(ends)
            a = []
            for j in path[::-1]:
                a.append(len(live))
                live.remove(j)
                live.update(full[j])
            assert live == set(range(1, 17))
            return a[::-1]

        free = item["free"]
        choices = []
        for j in sorted(set(arch["suffix"]) - set(free)):
            if not full[j] <= set(range(1, 25)) | set(free):
                continue
            add = free + [j]
            small, need = local(add)
            # Erasing an early packet reintroduces its last external inputs.
            failures = []
            for size in (1, 2, 3):
                for g in combinations(add, size):
                    keep = set().union(*(full[k] for k in set(add) - set(g))) | need
                    missing = set().union(*(full[k] for k in g)) - keep
                    if len(missing) > len(g):
                        failures.append([g, sorted(missing)])
            choices.append([j, failures])
        third = next((j for j, q in choices if q), choices[0][0])
        small, need = local(free + [third])
        prefix = assess(small, sum(1 << j for j in need), 21, {}, range(22, 25))
        suffix = [j for j in arch["suffix"] if j not in small]
        trace = loads(list(prefix["order"]) + suffix)
        assert max(trace) <= 21
        # A release contains every old schedule with the old suffix.
        small, need = local(free)
        corner = item["tests"][1]["defect"]
        at = frozenset(corner[0] + [v.bit_length() - 1 for v in corner[1]])

        @cache
        def live(s):
            return (need | set().union(*(full[j] for j in small.keys() - s))) - (
                small.keys() - s
            )

        @cache
        def complete(s, discard=0, cap=21):
            if len(live(s) - {discard}) > cap:
                return None
            if len(s) == len(small):
                return ()
            for j in sorted(small.keys() - s):
                if full[j] & (small.keys() - s):
                    continue
                q = complete(s | {j}, discard, cap)
                if q is not None:
                    return (j, *q)

        assert complete(at) is None
        relief = [
            [v, q] for v in sorted(live(at)) if (q := complete(at, v)) is not None
        ]
        first = [
            [j, sorted(live(at | {j}))]
            for j in sorted(small.keys() - at)
            if not full[j] & (small.keys() - at)
        ]
        path = list(complete(frozenset()))
        # Change only a contiguous six-operation window. Require one
        # common suffix. Every vertex is tested in the full signed DAG.
        family = set()
        for v in permutations(path[:6]):
            s = frozenset()
            for j in v:
                if full[j] & (small.keys() - s):
                    break
                s = s | {j}
                if len(live(s)) > 21:
                    break
            else:
                assert (
                    max(
                        loads(
                            list(v)
                            + path[6:]
                            + [j for j in arch["suffix"] if j not in free]
                        )
                    )
                    <= 21
                )
                family.add(v)

        def swap(v, i):
            return v[:i] + (v[i + 1], v[i]) + v[i + 2 :]

        topo = {
            v
            for v in permutations(path[:6])
            if all(not full[j] & set(v[i:]) for i, j in enumerate(v))
        }
        assert family <= topo
        braids = 0
        edges = squares = holes = 0
        for v in family:
            adj = [i for i in range(5) if swap(v, i) in family]
            edges += len(adj)
            for i, j in combinations(adj, 2):
                if j - i == 1 and all(
                    v[:i] + t + v[i + 3 :] in family for t in permutations(v[i : i + 3])
                ):
                    braids += 1
                if j - i > 1:
                    if swap(swap(v, i), j) in family:
                        squares += 1
                    else:
                        holes += 1
        result.append(
            dict(
                choices=choices,
                third=third,
                prefix=prefix,
                trace=trace,
                charges=charges,
                at=sorted(at),
                ready=first,
                relief=relief,
                plus=complete(at, 0, 22),
                window=[
                    path,
                    len(family),
                    edges // 2,
                    squares // 4,
                    holes,
                    len(topo),
                    braids // 6,
                ],
            )
        )
    return dict(result=result, periodic=periodic())

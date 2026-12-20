"""Interleaved stock schedules with literal occurrence and relation checks."""

import json
from collections import Counter
from functools import cache
from itertools import combinations
from time import perf_counter

from ..twentyfive import stock as prior
from .common import XXIV, get

old = prior.old


@cache
def signed(v):
    return min(old.orient(v))


@cache
def column(v):
    return tuple(map(old.support, v))


def negative(v):
    a, b, c = v
    return signed((tuple(-x for x in a), b, c))


def rule(op):
    a, b = op
    return min(tuple(sorted((*a, *map(negative, b)))), tuple(sorted((*b, *map(negative, a)))))


def split(x):
    a, b, c = map(signed, x)
    return (a,), tuple(sorted((b, c)))


def fixed(v):
    return tuple(
        tuple(sorted(signed(w.factors) for w in side))
        for side in (v.required_terms, v.produced_terms)
    )


class Search:
    def __init__(self, nodes, initial, interface):
        self.target, self.fwd, self.back = map(fixed, nodes[:3])
        self.G = signed(interface["target_witness"].factors)
        self.Z = signed(interface["r2_witness"].factors)
        self.Y, self.Q = [signed(v.factors) for v in nodes[1].produced_terms]
        self.P = self.fwd[0][0]
        self.nodes = nodes
        self.initial = initial
        self.interface = interface
        self.live = frozenset(signed(w.factors) for w in initial)
        self.table = {signed(w.factors): w for w in initial}
        for v in nodes[:3]:
            self.table.update(
                (signed(w.factors), w) for w in (*v.required_terms, *v.produced_terms)
            )
        self.table[self.Z] = interface["r2_witness"]
        avoid = {interface["protected_m_witness_id"], *interface["sealed_anchor_witness_ids"]}
        self.sources = [x.factors for x in initial if x.term_sha256 not in avoid]
        self.sealed = self.live - set(map(signed, self.sources))
        self.forbidden = {rule(self.fwd), rule(self.target)}
        assert rule(self.back) == rule(self.fwd) and len(self.sources) == 17

    def hydrate(self, word):
        def lookup(x):
            return self.table[x] if x in self.table else old.wire(x)

        known = dict(zip((self.target, self.fwd, self.back), self.nodes))
        operations = []
        for i, op in enumerate(word):
            if op in known:
                h = known[op]
            else:
                h = old.zero([lookup(v) for v in op[0]], [lookup(v) for v in op[1]], i)
            operations.append(h)
        heights, guards = old.replay(operations, self.initial, self.interface)
        assert all(guards.values())
        provenance = prior.lineage(self.initial, operations)
        return dict(
            steps=[h.to_data() for h in operations], heights=heights, guards=guards, uses=provenance
        )

    def plans(self, splits, merge, safe=True):
        # The inventory is fixed by the executed subset. Reject a duplicate
        # occurrence before continuing to another prefix.
        ops = (*splits, merge, self.back, self.fwd, self.target)
        n = len(ops)
        all_nodes = (1 << n) - 1
        if safe:
            assert len({rule(h) for h in ops}) == n - 1
        keys = sorted(self.live | {v for op in ops for side in op for v in side})
        idx = {v: 1 << i for i, v in enumerate(keys)}
        mask = lambda S: sum(idx[x] for x in S)
        c = {v: mask([x for x in keys if column(x) == column(v)]) for v in keys}
        plan = []
        for a, b in ops:
            if self.sealed.intersection(a) or len(set(map(column, b))) != len(b):
                return Counter(), None, 0
            plan.append((mask(a), mask(b), sum(c[x] for x in b)))
        first = None

        @cache
        def visit(p, l):
            nonlocal first
            if p == all_nodes:
                return Counter({(): 1}) if idx[self.G] & l and idx[self.Z] & l else Counter()
            result = Counter()
            for i, (before, after, space) in enumerate(plan):
                if p >> i & 1 or (l & before) != before:
                    continue
                l1 = l ^ before
                if l1 & space:
                    continue
                l1 |= after
                if l1.bit_count() > 32:
                    continue
                suffix = visit(p | 1 << i, l1)
                if suffix:
                    step = (i - len(splits),) if i >= len(splits) else ()
                    for path, multiplicity in suffix.items():
                        result[step + path] += multiplicity
            return result

        live = mask(self.live)
        out = visit(0, live)
        if out:
            p = 0
            first = []
            while p != all_nodes:
                for i, (a, b, space) in enumerate(plan):
                    if p >> i & 1 or a & live != a or space & (live ^ a):
                        continue
                    nxt = (live ^ a) | b
                    if nxt.bit_count() <= 32 and visit(p | 1 << i, nxt):
                        p |= 1 << i
                        first.append(ops[i])
                        live = nxt
                        break
                else:
                    raise AssertionError
        return out, first, visit.cache_info().currsize

    def scan(self):
        counts = Counter()
        hist = Counter()
        samples = {}
        seen = set()
        weak = Counter()
        for isQ, seq in prior.forests(self.sources, self.Y, self.Q, self.Z, self.P):
            kind = "Q" if isQ else "P"
            counts[kind + "_raw"] += 1
            splits = tuple(sorted(map(split, seq)))
            if splits in seen:
                continue
            seen.add(splits)
            counts[kind + "_unique"] += 1
            rules = set(map(rule, splits))
            good = len(rules) == len(splits) and not rules & self.forbidden
            counts[kind + "_clean"] += good
            pool = self.live - self.sealed
            for op in (*splits, self.back, self.fwd, self.target):
                pool = pool | set(op[1])
            for a, b in combinations(sorted(pool - {self.G}), 2):
                for t in prior.join(a, b):
                    m = (a, b), (signed(t),)
                    if m[1][0] == self.G:
                        continue
                    if not set(m[1]).isdisjoint(self.sealed):
                        continue
                    counts["joins"] += 1
                    legal = good and rule(m) not in rules | self.forbidden
                    if legal:
                        counts["clean_joins"] += 1
                    if any(self.G in u or self.G in v for u, v in splits):
                        continue
                    ans, path, k = self.plans(splits, m, legal)
                    counts["states"] += k
                    if not ans:
                        continue
                    weak.update(ans)
                    counts["solved"] += 1
                    if legal:
                        counts["clean_solved"] += 1
                        hist.update(ans)
                        samples.setdefault(kind, []).append(self.hydrate(path))
        return dict(
            counts=counts,
            success=sorted(hist.items()),
            legacy=sorted(weak.items()),
            samples=samples,
        )

    def absorb(self):
        counts = Counter()
        logs = {}
        hist = Counter()
        seen = set()
        for isQ, seq in prior.forests(self.sources, self.Y, self.Q, self.Z, self.P):
            splits = tuple(sorted(map(split, seq)))
            rules = set(map(rule, splits))
            if len(rules) < len(splits) or rules & self.forbidden:
                continue
            base = (*splits, self.back, self.fwd, self.target)
            available = self.live - self.sealed
            used = set()
            for h in base:
                available |= set(h[1])
                used |= set(h[0])
            free = available - used - {self.G, self.Z}
            for h in splits:
                (u,), (a, b) = h
                for v, r in ((a, b), (b, a)):
                    if r not in free:
                        continue
                    other = negative(r)
                    merge = tuple(sorted((u, other))), (v,)
                    assert rule(merge) == rule(h)
                    for w in sorted(free - {r}):
                        for z in prior.join(w, r):
                            more = (w,), tuple(sorted((signed(z), other)))
                            counts["attempt"] += 1
                            if rule(more) in rules | self.forbidden:
                                continue
                            new = tuple(sorted((more, *[op for op in splits if op != h])))
                            if (new, merge) in seen:
                                continue
                            seen.add((new, merge))
                            if any(self.G in w or self.G in z for w, z in new):
                                continue
                            counts["families"] += 1
                            ans, path, k = self.plans(new, merge)
                            hist.update(ans)
                            counts["states"] += k
                            if ans:
                                counts["success"] += 1
                                if "any" not in logs:
                                    logs["any"] = self.hydrate(path)
        return dict(counts=counts, success=sorted(hist.items()), examples=logs)

    def lower(self):
        facts = []
        for a, b in (("P", "Q"), ("P", "Y"), ("P", "Z"), ("Y", "Q"), ("Y", "Z"), ("Q", "Z")):
            A, B = getattr(self, a), getattr(self, b)
            pair = min(old.sharing(z, A, B)[0] for z in self.sources)
            siblings = list(prior.join(A, B))
            direct = list(prior.join(A, negative(B)))
            facts.append([a, b, pair, bool(siblings), bool(direct)])
        assert facts == [
            ["P", "Q", 6, False, True],
            ["P", "Y", 6, False, True],
            ["P", "Z", 6, False, False],
            ["Y", "Q", 5, True, False],
            ["Y", "Z", 5, False, False],
            ["Q", "Z", 7, False, False],
        ]
        return facts


def run(times, inputs):
    begin = perf_counter()
    binding, interfaces, t, nodes, initial, _, _, interface = old.prior.setup()
    assert old.prior.selector(binding, interfaces, t, nodes)
    times["setup"] = perf_counter() - begin
    begin = perf_counter()
    before = get("stock")
    prev = get("stock", XXIV)
    reused = prior.experiment(t, nodes, initial, interface)
    assert json.loads(json.dumps(reused)) == {k: before[k] for k in reused}
    assert reused["counts"]["legal"] == 80
    assert before["control"] == prev["control"]
    check = old.restored_pair(nodes, initial, interface)
    assert json.loads(json.dumps(check)) == prev["at_33"]
    avoid = {interface["protected_m_witness_id"], *interface["sealed_anchor_witness_ids"]}
    sources = [x for x in initial if x.term_sha256 not in avoid]
    check = old.shared_program(sources, initial, interface, nodes)
    assert json.loads(json.dumps(check)) == prev["shared"]
    times["controls"] = perf_counter() - begin
    s = Search(nodes, initial, interface)
    begin = perf_counter()
    result = s.scan()
    times["schedules"] = perf_counter() - begin
    begin = perf_counter()
    other = s.absorb()
    times["transfers"] = perf_counter() - begin
    begin = perf_counter()
    pairs = s.lower()
    times["lower"] = perf_counter() - begin
    from plan29_input import hydrate_bridge_node

    for samples in result["samples"].values():
        for w in samples:
            ops = tuple(map(hydrate_bridge_node, w["steps"]))
            assert old.prior.selector(binding, interfaces, t, ops)
            assert old.replay(ops, initial, interface) == (w["heights"], w["guards"])
            assert len({rule(fixed(op)) for op in ops}) == len(ops) - 1
    return dict(
        result=result,
        absorbed=other,
        pairs=pairs,
        control=reused["counts"],
        original=before["original"],
        splits=before["splits"],
    )

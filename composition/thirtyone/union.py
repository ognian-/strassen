"""Nonrectangular packets in two adjacent fibres. One common onward block."""

from collections import Counter, defaultdict
from functools import cache, reduce
from operator import or_

from ..thirty.union import maximal, u


def solve(t, states, rules):
    answers = []

    def extend(held, steps, target, say, ask):
        groups = defaultdict(list)
        arrivals = defaultdict(list)
        graph = defaultdict(set)
        for k, r in held.items():
            a = k[0]
            groups[a].append(k)
            for i, h in enumerate(steps[k]):
                b = target(h)[0]
                if a != b:
                    arrivals[b].append(
                        (a, tuple((m | 1 << i, v) for m, v in r.items()))
                    )
                    graph[a].add(b)

        @cache
        def domain(a):
            masks = sorted(held[groups[a][0]])
            assert all(sorted(held[z]) == masks for z in groups[a])
            index = {m: 12 * j for j, m in enumerate(masks)}
            close = {}
            # A mask reaches every one of its supersets inside this fibre.
            for m in masks:
                close[m] = sum(1 << index[h] for h in masks if m & h == m)
            outs = defaultdict(list)
            for i in range(14):
                b = t[a | 1 << i]
                assert all(t[m | 1 << i] == b for m in masks)
                if b != a:
                    outs[b].append(i)

            def pack(packet):
                return reduce(or_, (close[m] * v for m, v in packet), 0)

            full = sum(4095 << index[m] for m in masks)
            votes = [
                sum(
                    (ask(m, 1 << j) >> k & 1) << (index[m] + j)
                    for m in masks
                    for j in range(12)
                )
                for k in range(4)
            ]
            menu = maximal(
                full & ~(votes[x] | votes[y]) for x in (0, 1) for y in (2, 3)
            )
            transitions = []
            for b, edits in outs.items():
                for i in edits:
                    choices = maximal(
                        sum(held[k][m | 1 << i] << index[m] for m in masks)
                        for k in groups[b]
                    )
                    transitions.append((b, choices))
            return masks, index, pack, menu, transitions, outs

        @cache
        def allowed(a, other):
            masks, idx, pack, menu, transitions, outs = domain(a)
            for z, choices in transitions:
                if z != other:
                    menu = maximal(x & y for x in menu for y in choices)
            # Greatest closed subset of each available packet.
            opt = maximal(
                sum(
                    (
                        reduce(
                            int.__and__,
                            ((x >> idx[h]) & 4095 for h in masks if m & h == m),
                        )
                    )
                    << idx[m]
                    for m in masks
                )
                for x in menu
            )
            need = maximal(
                [pack([(m, 1 << j) for m in masks]) for j in range(12)]
                + [pack(packet) for src, packet in arrivals[a] if src != other]
            )
            return opt, need

        @cache
        def cover(menu, need):
            if not need:
                return ()
            v = min(need, key=lambda y: sum(not y & ~x for x in menu))
            best = None
            for x in menu:
                if v & ~x:
                    continue
                q = cover(menu, tuple(y for y in need if y & ~x))
                if q is not None and (best is None or len(q) + 1 < len(best)):
                    best = (x, *q)
            return best

        for a, b in sorted(
            (a, b)
            for a in graph
            for b in graph[a]
            if a not in graph.get(b, ()) and min(len(groups[a]), len(groups[b])) > 1
        ):
            k = len(groups[a]) + len(groups[b])
            # Preimages of every target choice under all insertions leading to b.
            left, need = allowed(a, b)
            right, must = allowed(b, a)
            masks, idx, pack, _, _, outs = domain(a)
            _, bi, send, *_ = domain(b)
            pre = {
                y: sum(
                    reduce(
                        int.__and__,
                        (
                            (y >> bi[h | 1 << i]) & 4095
                            for h in masks
                            if h & m == m
                            for i in outs[b]
                        ),
                    )
                    << idx[m]
                    for m in masks
                )
                for y in right
            }
            # Price one left packet per class. Permit extra targets even
            # after every outside obligation has been covered.
            best = None

            def scan(q, ys):
                nonlocal best
                if len(ys) + 1 > k or (best and len(ys) + 1 >= best[0]):
                    return
                menu = maximal(x & pre[y] for x in left for y in ys)
                missing = [z for z in need if all(z & ~x for x in menu)]
                if not q and not missing:
                    X = cover(menu, need)
                    assert X
                    score = len(X) + len(ys)
                    if score <= k and (not best or score < best[0]):
                        best = [score, X, ys]
                    if score == len(ys) + 1:
                        return
                    options = [
                        y
                        for y in right
                        if y not in ys
                        and any(x & pre[y] & ~v for x in left for v in menu)
                    ]
                else:
                    options = min(
                        [[y for y in right if not v & ~y] for v in q]
                        + [
                            [
                                y
                                for y in right
                                if not v & ~pre[y] and any(not v & ~x for x in left)
                            ]
                            for v in missing
                        ],
                        key=len,
                    )
                for y in options:
                    if y in ys:
                        continue
                    nxt = tuple(sorted((*ys, y)))
                    if nxt in seen:
                        continue
                    seen.add(nxt)
                    scan(tuple(v for v in q if v & ~y), nxt)

            seen = set()
            scan(must, ())
            if best:
                _, X, Y = best
                for grp, blocks, req, external in ((a, X, need, b), (b, Y, must, a)):
                    ms, index, packet, _, steps0, _ = domain(grp)
                    assert all(any(not v & ~x for x in blocks) for v in req)
                    for x in blocks:
                        assert x == packet([(m, (x >> index[m]) & 4095) for m in ms])
                        votes = reduce(
                            or_, (ask(m, (x >> index[m]) & 4095) for m in ms)
                        )
                        assert not votes & (votes >> 1) & 5
                        assert all(
                            z == external or any(not x & ~v for v in opts)
                            for z, opts in steps0
                        )
                for x in X:
                    packet = send(
                        [
                            (m | 1 << i, (x >> idx[m]) & 4095)
                            for m in masks
                            for i in outs[b]
                        ]
                    )
                    assert any(not packet & ~y for y in Y)
            answers.append([a, b, k, best, len(seen)])

    cert = u.augment(t, states, rules, extend=extend)
    return dict(
        control=cert["states"],
        trials=len(answers),
        profile=sorted(
            Counter(k - w[0] if w else -1 for a, b, k, w, n in answers).items()
        ),
        improved=[v for v in answers if v[3] and v[3][0] < v[2]],
        failed=[[a, b] for a, b, _, w, _ in answers if not w],
        examples=answers[:3],
    )


def run(times, inputs):
    roots = u.get("union", u.XXV)["rows"]
    with u.TemporaryDirectory() as d:
        raw = u.check_output(
            [u.build(d, "union", u.HERE)], input=u.inputs_(roots, [7, 11]), text=True
        )
    data = iter(raw.splitlines())
    output = []
    for j in (7, 11):
        assert int(next(data)) == j
        for _ in range(129):
            next(data)
        rules = [tuple(map(int, next(data).split())) for _ in range(16384)]
        for _ in range(2):
            while next(data) != "-1":
                pass
        t, _ = u.old.partition(roots[j])
        output.append(solve(t, u.cover(t, rules), rules))
    return output

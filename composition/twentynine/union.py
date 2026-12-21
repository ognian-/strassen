"""Reassign whole incoming packets separately, then propagate their union."""

from collections import defaultdict
from functools import reduce
from operator import or_

from ..twentyeight import union as u
from .common import old


def improve(t, states, rules, reverse):
    changes = []
    states = states.copy()

    def extend(held, steps, target, say, ask):
        groups = defaultdict(set)
        arrivals = defaultdict(set)
        for k in held:
            groups[k[0]].add(k)
            steps[k] = list(map(target, steps[k]))
            for i, z in enumerate(steps[k]):
                arrivals[z].add((k, i))
        for drop in sorted(list(held), reverse=reverse):
            other = sorted(groups[drop[0]] - {drop})
            if not other:
                continue
            add = {}
            more = {}
            redirects = {}

            def try_add(dest, items):
                pending = [(dest, m, v) for m, v in items]
                delta = {}
                votes = {}
                while pending:
                    k, m, v = pending.pop()
                    if k == drop:
                        return False
                    v &= ~(held[k][m] | add.get((k, m), 0) | delta.get((k, m), 0))
                    if not v:
                        continue
                    y = votes.get(k, more.get(k, say[k])) | ask(m, v)
                    if y & (y >> 1) & 5:
                        return False
                    votes[k] = y
                    delta[k, m] = delta.get((k, m), 0) | v
                    for i, h in enumerate(steps[k]):
                        z = m | 1 << i
                        if m != z:
                            pending.append((redirects.get((k, i), h), z, v))
                for q, v in delta.items():
                    add[q] = add.get(q, 0) | v
                more.update(votes)
                return True

            ok = True
            for k, i in sorted(arrivals[drop]):
                if k == drop:
                    continue
                packet = [
                    (m | 1 << i, v | add.get((k, m), 0)) for m, v in held[k].items()
                ]
                h = next((z for z in other if try_add(z, packet)), None)
                if h is None:
                    ok = False
                    break
                redirects[k, i] = h
            if not ok:
                continue
            for i in range(12):
                if not any(
                    try_add(k, [(m, 1 << i) for m in held[drop]]) for k in other
                ):
                    ok = False
                    break
            if not ok:
                continue
            for (k, i), z in redirects.items():
                steps[k][i] = z
                arrivals[z].add((k, i))
            for i, z in enumerate(steps[drop]):
                arrivals[z].discard((drop, i))
            for (k, m), v in add.items():
                held[k][m] |= v
            say.update(more)
            changes.append([drop, len(add), len(redirects)])
            groups[drop[0]].remove(drop)
            del held[drop]
        for k in held:
            for i in range(12):
                assert any(
                    all(v >> i & 1 for v in held[z].values()) for z in groups[k[0]]
                )
            for m in held[k]:
                assert reduce(or_, (held[z][m] for z in groups[k[0]])) == 4095
        # The old verifier follows original reset labels. A reset is now
        # directed to the same state throughout each fibre.
        for r in groups:
            states[r] = tuple(k[1] for k in groups[r])

    cert = u.augment(t, states, rules, extend=extend)
    return dict(changes=changes, states=cert["states"], extra=cert["extra"])


def run(times, inputs):
    roots = u.get("union", u.XXV)["rows"]
    with u.TemporaryDirectory() as d:
        raw = u.check_output(
            [u.build(d, "union", u.HERE)], input=u.inputs_(roots, [7, 11]), text=True
        )
    data = iter(raw.splitlines())
    panel = old("union")
    output = []
    for j in [7, 11]:
        assert int(next(data)) == j
        for _ in range(129):
            next(data)
        rules = [tuple(map(int, next(data).split())) for _ in range(16384)]
        for _ in range(2):
            while next(data) != "-1":
                pass
        t, _ = u.old.partition(roots[j])
        states = u.cover(t, rules)
        assert u.augment(t, states, rules)["states"] == panel["rows"][j]["upper"]
        output.append([j, *[improve(t, states, rules, rev) for rev in [False, True]]])
    return output

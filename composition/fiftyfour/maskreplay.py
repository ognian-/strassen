"""Replay a common suffix before discarding a more expensive history."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from math import prod

from ..fortysix.compiler import graph, plan
from ._components import pieces
from ._patchdiagram import diagrams
from ._rdic import Catalogue, Trial
from .common import past


def compiler():
    """Only viable cuts, labelled single-use gates, charge on arrival."""
    m, live, edges, value = graph(plan(past(45, "third")["cases"][1874][1:]))
    todo = [m]
    before = {m: ()}
    out = {}
    price = {}
    for u in todo:
        p = len(live(u))
        price[u] = max(p - 14, 0) + max(p - 15, 0)
        out[u] = {i: v for i, v in edges(u) if value(v)[2] < 999}
        for i, v in out[u].items():
            if v not in before:
                todo.append(v)
                before[v] = before[u] + (i,)
    assert len(out) == 17053 and value(m)[2] == 105

    @cache
    def first(x, y):
        # A receipt is either refusal or the charge of the new cut.
        choices = []
        for i in sorted(out[x].keys() | out[y].keys()):
            a, b = out[x].get(i), out[y].get(i)
            if a is None or b is None or price[a] != price[b]:
                return (i,)
            choices.append((i, *first(a, b)))
        return min(choices, key=lambda w: (len(w), w))

    def tape(u, word):
        bill = []
        for i in word:
            u = out[u].get(i)
            if u is None:
                bill.append(None)
                break
            bill.append(price[u])
        return bill

    # Compare histories of equal length with the same cut price and
    # identical first readings, even if all next gates are disclosed.
    buckets = defaultdict(list)
    for u in sorted(out):
        row = tuple(sorted((i, price[v]) for i, v in out[u].items()))
        buckets[u.bit_count(), price[u], row].append(u)
    hist = Counter()
    longest = ()
    for S in buckets.values():
        for x, y in combinations(S, 2):
            w = first(x, y)
            hist[len(w)] += 1
            if len(w) > len(longest):
                longest, pair = w, (x, y)
    assert min(hist) >= 2
    first.cache_clear()
    return {
        "viable": len(out),
        "classes": len(buckets),
        "shortest": sorted(hist.items()),
        "masks": pair,
        "prefixes": [before[x] for x in pair],
        "extra": longest,
        "charges": [tape(x, longest) for x in pair],
    }


def folds():
    cells = past(24, "dispatch")["cells"]
    masks = [v for v in range(512) if v & 258 == 258]
    bits = tuple(1 << i for i in range(9))

    @cache
    def pair(x, y):
        # A query after each letter can name a different price cell.
        bad = next((i for i, c in enumerate(cells) if not c[x] & c[y]), None)
        here = int(bad is not None)
        fresh = [(b, pair(x | b, y | b)) for b in bits if not (x | y) & b]
        # For first separation allow every letter that changes either mask.
        if x == y:
            return None, None, 0, ()
        if here:
            shortest = ()
        else:
            words = [
                (b, *w)
                for b in bits
                if not x & y & b
                if (w := pair(x | b, y | b)[1]) is not None
            ]
            shortest = min(words, key=lambda w: (len(w), w))
        best, tail = max([(0, ())] + [(s[2], (b, *s[3])) for b, s in fresh])
        return bad, shortest, here + best, tail

    depths, fresh = Counter(), Counter()
    slow = ()
    peak = -1
    for x, y in combinations(masks, 2):
        bad, w, amount, tail = pair(x, y)
        depths[len(w)] += 1
        fresh[amount] += 1
        if len(w) > len(slow):
            slow = w
            a, b = x, y
            for z in w:
                a, b = a | z, b | z
            delay = [x, y, w, pair(a, b)[0]]
        if amount > peak:
            peak = amount
            ids = [bad]
            a, b = x, y
            for z in tail:
                a, b = a | z, b | z
                ids.append(pair(a, b)[0])
            witness = [x, y, tail, ids]
    assert sorted(depths.values()) == [5, 121, 2094, 5908]
    pair.cache_clear()
    return {
        "first": sorted(depths.items()),
        "delay": delay,
        "fresh": sorted(fresh.items()),
        "witness": witness,
    }


def reduce_patches(trial):
    # Keep one cheapest concrete patch per class of outgoing packets.
    D, fail, costs, widths = diagrams(trial)
    conflicts, missed, over = D.contract(fail)
    assert not missed and not over and not D.coefficients(widths)
    pick = {x: D.local[x][1] for x in D.rep}
    axes = [sorted(pick[x] for x in row) for row in D.options]
    denied = {x: set() for row in axes for x in row}
    for x, y in conflicts:
        denied[pick[x]].add(pick[y])
        denied[pick[y]].add(pick[x])
    c = Counter()
    for S, v in D.coefficients(costs).items():
        if not any(pair in conflicts for pair in combinations(S, 2)):
            assert 0 < len(S) <= 3
            c[tuple(pick[x] for x in S)] += v
    for x in D.rep:
        c[pick[x],] += D.local[x][0]
    amount = {pick[x]: D.count[x] for x in D.rep}
    ties = {pick[x]: D.cheapest[x] for x in D.rep}
    return axes, denied, c, amount, ties


def charts(axes, denied, c):
    """All partial histories. The tuple lists local IDs by address."""
    states = {}
    label = {}
    groups = defaultdict(list)

    def visit(lo, mask, prefix, forbidden, cost):
        states[prefix] = cost
        label[prefix] = mask
        groups[mask].append(prefix)
        for i in range(lo, len(axes)):
            for x in axes[i]:
                if x in forbidden:
                    continue
                delta = c[x,] + sum(c[y, x] for y in prefix)
                delta += sum(c[y, z, x] for y, z in combinations(prefix, 2))
                visit(
                    i + 1,
                    mask | (1 << i),
                    prefix + (x,),
                    forbidden | denied[x],
                    cost + delta,
                )

    visit(0, 0, (), set(), 0)
    return states, label, groups


def attach(x, y):
    return tuple(sorted(x + y))


def splits(w):
    # Both pieces are nonempty.
    for mask in range(1, (1 << len(w)) - 1):
        a, b = [], []
        for i, x in enumerate(w):
            (a if mask >> i & 1 else b).append(x)
        yield tuple(a), tuple(b)


def bounds(states, label, groups, ties):
    """Cutoffs for a forced concrete suffix and for free addresses."""
    raw, universal, open_best = (), (), ()
    fixed, free_some, free_all = (), (), ()
    fixed_hist, free_hist = Counter(), Counter()
    by_permission = {}
    atoms = tuple(singletons(groups))
    floors = {m: min(map(states.get, G)) for m, G in groups.items()}
    for x in states:
        by_permission[x] = tuple(z for z in atoms if attach(x, z) in states)
    floor_id = {m: min((states[t], t) for t in g) for m, g in groups.items()}
    for mask, family in groups.items():
        total = min(states[x] for x in family)
        if mask.bit_count() < 2:
            continue
        contexts = defaultdict(list)
        best_path = []
        for w in family:
            worst = (0, (), ())
            for x, y in splits(w):
                contexts[y].append(x)
                if states[w] == total:
                    floor = floors[label[x]]
                    worst = max(worst, (states[x] - floor, x, y))
            if states[w] == total:
                best_path.append((worst[0], w))
                free_all = max(free_all, worst)
        open_best = max(open_best, min(best_path))
        cuts = defaultdict(list)
        for y, roots in contexts.items():
            P = label[roots[0]]
            floor, cheapest = floor_id[P]
            debt = [(states[attach(x, y)] - states[x], x) for x in roots]
            lo, a = min(debt)
            hi, b = max(debt)
            raw = max(raw, (hi - lo, a, b, y))
            if by_permission[a] == by_permission[b]:
                universal = max(universal, (hi - lo, a, b, y))
            optimum = min(states[attach(x, y)] for x in roots)
            wins = [
                (states[x] - floor, x) for x in roots if states[attach(x, y)] == optimum
            ]
            first, last = min(wins), max(wins)
            fixed_hist[first[0], last[0]] += 1
            fixed = max(fixed, (first[0], last[0], first[1], cheapest, y))
            if optimum == total:
                cuts[P].append(first)
        for P, wins in cuts.items():
            best = min(wins)
            free_hist[best[0]] += 1
            free_some = max(free_some, (best[0], best[1], P, mask))
    assert raw[0] == universal[0]
    assert free_some[0] == open_best[0]
    assert fixed[0] == max(t for _, t in fixed_hist)
    return {
        "replay": universal,
        "forced": fixed,
        "forced_hist": sorted(fixed_hist.items()),
        "open_one": free_some,
        "open_all": free_all,
        "all_orders": open_best,
        "open_hist": sorted(free_hist.items()),
        "permission_classes": len({(label[x], a) for x, a in by_permission.items()}),
        "optimal_multiplicity": sum(
            prod(ties[j] for j in w)
            for m, family in groups.items()
            for w in family
            if states[w] == floors[m]
        ),
    }


def singletons(groups):
    for m, family in groups.items():
        if m.bit_count() == 1:
            yield from family


def observations(states, label, groups):
    atoms = tuple(singletons(groups))
    words, classes = {}, {}
    total = Counter()
    unresolved = opposite = refused = ()
    # A concrete label is prescribed in "commands". In "requests" either
    # participant can use the best available action on the requested slot.
    requests = {}
    seen = Counter()
    for m in sorted(groups, key=int.bit_count, reverse=True):
        commands, menus = {}, {}
        rows = [set() for _ in range(5)]
        for x in groups[m]:
            full = tuple(
                (i[0], states[w] - states[x], words[w])
                for i in atoms
                if (w := attach(x, i)) in states
            )
            one = tuple((j, v) for j, v, _ in full)
            idx = words[x] = classes.setdefault(full, len(classes))
            assert commands.setdefault(one, idx) == idx
            steps = tuple(i for i, v in one)
            if steps not in menus and menus:
                for other, y in menus.items():
                    z = min(set(steps) ^ set(other))
                    witness = (m, x, y, z) if z in steps else (m, y, x, z)
                    if not refused or (len(x), m) < (len(refused[1]), refused[0]):
                        refused = witness
            menus[steps] = x
            price = {0: 0}
            for i, delta, _ in full:
                for suffix, v in requests[attach(x, (i,))].items():
                    mask = label[(i,)] | suffix
                    if mask not in price or price[mask] > delta + v:
                        price[mask] = delta + v
            requests[x] = price
            rows[0].add(idx)
            cur = states[x]
            for d in range(1, 4):
                sig = tuple(
                    sorted((b, v) for b, v in price.items() if b.bit_count() <= d)
                )
                rows[d].add((cur, sig))
            rows[4].add((cur, tuple(sorted(price.items()))))
        total.update({str(j): len(row) for j, row in enumerate(rows)})
        mini = defaultdict(dict)
        for x in groups[m]:
            price = requests[x]
            key = (
                states[x],
                tuple(sorted((k, v) for k, v in price.items() if k.bit_count() == 1)),
            )
            signature = tuple(sorted(price.items()))
            if signature in mini[key]:
                continue
            for y in mini[key].values():
                other = requests[y]
                # Check that all compatible sets of address requests agree
                # on feasibility once the one-step menus agree.
                assert price.keys() == other.keys()
                better = min(
                    ((k.bit_count(), k) for k in price if price[k] < other[k]),
                    default=(),
                )
                worse = min(
                    ((k.bit_count(), k) for k in price if price[k] > other[k]),
                    default=(),
                )
                d = min(t[0] for t in (better, worse) if t)
                seen[d] += 1
                unresolved = max(
                    unresolved, (d, x, y, min(t for t in (better, worse) if t)[1])
                )
                if better and worse:
                    opposite = max(opposite, (d, x, y, better[1], worse[1]))
            mini[key][signature] = x

    def witness(data):
        _d, x, y, *suffixes = data
        parts = []
        for mask in suffixes:
            trials = []
            for h in (x, y):
                target = states[h] + requests[h][mask]
                pick = min(
                    a for a in groups[mask] if states.get(attach(h, a)) == target
                )
                trials.append([pick, target])
            parts.append([mask, trials])
        return [label[x], states[x], x, y, parts]

    return {
        "concrete": total["0"],
        "unique_untyped": len(classes),
        "free": [total[str(i)] for i in range(1, 5)],
        "delayed_pairs": sorted(seen.items()),
        "refusal": refused,
        "latest": witness(unresolved),
        "opposing": witness(opposite),
    }


def control(src, trial, bounds, tests):
    # Evaluate each path in the full 261-source instance, including all
    # unmodified components. Check exact ordered inputs before each change.
    v = Trial(src, ())
    full = {term[:2]: i for i, term in enumerate(v.trials)}
    assert len(full) == len(v.trials)
    loc = [full[t[:2]] for t in trial.trials]
    rows = {}

    def path(seq):
        for i in range(len(seq) + 1):
            part = seq[:i]
            if part in rows:
                continue
            here = trial.evaluate(part, require_same=True)
            there = v.evaluate(tuple(loc[j] for j in part), require_same=True)
            if here is None:
                assert there is None
                rows[part] = None
            else:
                assert here[0] == trial.extra and there == (
                    v.extra,
                    v.bill + here[1] - trial.bill,
                )
                rows[part] = there[1]

    _, a, b, y = bounds["replay"]
    path(a + y)
    path(b + y)
    _, _, a, b, y = bounds["forced"]
    path(a + y)
    path(b + y)
    _, x, y, j = tests["refusal"]
    path(x + (j,))
    path(y + (j,))
    for name in ("latest", "opposing"):
        _, _, x, y, pairs = tests[name]
        for _, (left, right) in pairs:
            path(x + left[0])
            path(y + right[0])
    path(bounds["open_all"][1] + bounds["open_all"][2])
    return {
        "base": v.bill,
        "local": trial.bill,
        "map": loc,
        "full_prefixes": sorted(rows.items()),
    }


def run(times, inputs):
    src = Catalogue(times)
    names = [10854, 11319, 11754]
    section = next(sub for sub, g, _, _ in pieces(src) if g == names)
    trial = Trial(section, ())
    axes, denied, c, amount, ties = reduce_patches(trial)
    states, label, groups = charts(axes, denied, c)
    physical = sum(prod(amount[j] for j in w) for w in states)
    assert (len(axes), len(trial.trials), len(states), len(groups), physical) == (
        12,
        167,
        72270,
        412,
        272866590,
    )
    # Independent execution of all terms needed by the degree-three expansion.
    audit = Counter()
    for w, f in states.items():
        if len(w) <= 3:
            assert trial.evaluate(w, require_same=True) == (trial.extra, trial.bill + f)
            audit[len(w)] += 1
    data = bounds(states, label, groups, ties)
    tests = observations(states, label, groups)
    return {
        "component": names,
        "marks": [],
        "axes": axes,
        "labels": "representative, multiplicity, cheapest multiplicity, incompatible bits",
        "packets": [
            [x, amount[x], ties[x], sum(1 << y for y in denied[x])]
            for x in sorted(amount)
        ],
        "coefficients": sorted((s, v) for s, v in c.items() if v),
        "assignments": physical,
        "reduced": len(states),
        "masks": len(groups),
        "verified": sorted(audit.items()),
        "proof": data,
        "observations": tests,
        "control": control(src, trial, data, tests),
        "compiler": compiler(),
        "folds": folds(),
    }

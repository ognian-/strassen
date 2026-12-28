"""Physical two-loan barriers, a third blocked column and a marked cut."""

import json
from collections import Counter, defaultdict, deque
from functools import cache
from itertools import combinations, permutations

from ..fiftyfive.pricecut import take
from ..fiftyfour import _signed as s
from ..fiftyfour._legalorders import transition
from ..fortyseven.common import past


def cases():
    source = past(54, "stock")
    previous = past(54, "signedorder")["words"]
    words = s.source()
    p = json.loads(s.FILE.read_text())
    for key in ["508", "509", "539", "565"]:
        params = s.from_inputs(source["inputs"], int(key))
        word, _ = s.insert(words[int(key)], p["circuits"][key], p["pairs"])
        history = s.history(*params, word)
        for g in previous[key]["groups"]:
            if not g.get("flips"):
                continue
            k, h, d = history["slots"][g["start"]]
            v = [word[g["start"] + j] for j in g["common"]]
            h = set(h)
            d = Counter(d)
            for j, z in enumerate(v):
                if j in [i[0] for i in g["flips"]]:
                    yield int(key), k, j, h, d, v[j : j + 4], params
                h, d = transition(h, d, *z[1:])


def join(x, y):
    h = (x ^ y) & (s.NEG - 1)
    if not h:
        return None
    j = (h.bit_length() - 1) // 7
    if h & ~(127 << (7 * j)):
        return None
    a, b = [s.F[s.factor(v, j) + 81 * (v >> 21)] for v in (x, y)]
    z = s.FI.get(tuple(c + d for c, d in zip(a, b, strict=True)))
    if z is None:
        return None
    return x & ((s.NEG - 1) ^ (127 << (7 * j))) | (z % 81) << (7 * j) | (z // 81) << 21


@cache
def splits(u):
    out = []
    for j in range(3):
        for k in range(162):
            a = (
                u & ((s.NEG - 1) ^ (127 << (7 * j)))
                | (k % 81) << (7 * j)
                | (k // 81) << 21
            )
            b = join(u, a ^ s.NEG)
            if b is None or b <= a or s.column(b) == s.column(a):
                continue
            assert join(a, b) == u
            out.append((a, b))
    return out


def exterior(k, h, d, g, params):
    """All disjoint reversible walks holding the four loan operations fixed."""
    _, protected, t = params
    used = {s.column(t) for a in g for t in a[2:]}
    root = frozenset(x for x in h - set(protected) if s.column(x) not in used)
    closed = set(map(s.column, h - root)) | used
    want, give = s.sides(t[k])
    assert len(give) == 1 and set(map(s.column, want)) <= used
    seen = {(root, tuple(sorted(d.elements())))}
    work = deque(seen)
    transitions = hits = 0
    while work:
        live, debt = work.popleft()
        cols = set(map(s.column, live)) | closed
        hits += s.column(give[0]) in cols
        nexts = []
        for x, y in combinations(sorted(live - set(debt)), 2):
            v = join(x, y)
            if v is not None and s.column(v) not in cols:
                nexts.append((live - {x, y} | {v}, tuple(sorted((*debt, v)))))
        for v in live & set(debt):
            remaining = list(debt)
            remaining.remove(v)
            for x, y in splits(v):
                if (
                    {x, y} & set(protected)
                    or {s.column(x), s.column(y)} & cols
                    or {x, y} & set(debt)
                ):
                    continue
                nexts.append((live - {v} | {x, y}, tuple(remaining)))
        transitions += len(nexts)
        for nxt in nexts:
            if nxt not in seen:
                seen.add(nxt)
                work.append(nxt)
    return [len(seen), transitions, hits]


def orders(chains):
    if not any(chains):
        yield ""
        return
    for i, c in enumerate(chains):
        if c:
            for w in orders([*chains[:i], c[1:], *chains[i + 1 :]]):
                yield c[0] + w


def classes(legal):
    """Actual adjacent exchanges with fixed named occurrences."""
    unseen = set(legal)
    groups = []
    while unseen:
        u = min(unseen)
        unseen.remove(u)
        group = {u}
        todo = [u]
        while todo:
            x = todo.pop()
            for j in range(len(x) - 1):
                y = x[:j] + x[j + 1] + x[j] + x[j + 2 :]
                if y in unseen:
                    group.add(y)
                    todo.append(y)
                    unseen.remove(y)
        groups.append(group)
    return groups


def walks(k, h, d, g, params, extra):
    m = dict(zip("AaBb", g, strict=True))
    chains = ["Aa", "Bb"]
    if extra:
        assert 770323 not in params[1] and s.column(770323) not in set(map(s.column, h))
        h = h | {770323}
        m.update(
            {
                "D": (k, 1, 773915, 770075, 2867483),
                "C": (k, 2, 2867483, 770323, 770361),
                "c": (k, 1, 770361, 2867483, 770323),
                "d": (k, 2, 770075, 2867483, 773915),
            }
        )
        chains.append("DCcd")
    for v in m.values():
        u = s.label(*v[1:])
        assert s.axis(*u) in range(3) and not set(u[:2]) & set(params[1])
    root = k, frozenset(h), tuple(sorted(d.elements()))
    legal = {}
    peak = len(h)
    for w in orders(chains):
        path = [root]
        for c in w:
            new = take(params[2], path[-1], m[c])
            if new is None or new[0] != k:
                break
            path.append(new)
        else:
            legal[w] = path
            peak = max(peak, max(len(z[1]) for z in path))
    assert len({tuple(q[-1]) for q in legal.values()}) == 1
    assert peak <= 31
    return m, legal, peak


def journeys(loops, root, T):
    m = {
        k: v
        for t, loan in loops.items()
        for k, v in zip(t + t.lower(), loan, strict=True)
    }
    legal = {}
    for word in orders(["Aa", "Bb", "Cc"]):
        walk = [root]
        for x in word:
            v = take(T, walk[-1], m[x])
            if v is None or v[0] != root[0]:
                break
            walk.append(v)
        else:
            assert walk[-1] == root
            legal[word] = walk
    endpoints = ["".join(j + j.lower() for j in v) for v in permutations("ABC")]
    result = []
    for r in range(7):
        source = endpoints[0]
        paths = {source: [source]}
        queue = deque(paths)
        while queue:
            w = queue.popleft()
            for j in range(len(w) - 1):
                y = w[:j] + w[j + 1] + w[j] + w[j + 2 :]
                if (
                    y in legal
                    and y not in paths
                    and legal[y][r][2] == legal[source][r][2]
                ):
                    paths[y] = paths[w] + [y]
                    queue.append(y)
        result.append(
            [len(paths), [len(paths[t]) - 1 if t in paths else -1 for t in endpoints]]
        )
        if r == 0:
            witness = paths
    return {
        "size": len(legal),
        "targets": endpoints,
        "routes": result,
        "free": {x: witness.get(x) for x in endpoints},
    }


def separations(paths):
    """Compare global unswappable pairs to retaining the unordered prefix."""
    out = []
    for r, group in [
        (2, {w for w, q in paths.items() if not {2873145, 2868793} & set(q[2][2])}),
        (3, {w for w, q in paths.items() if q[3][2] == (2672147,)}),
    ]:
        frozen = []
        for a, b in combinations("AaBbDCcd", 2):
            if len({w.index(a) < w.index(b) for w in group}) == 1:
                continue
            if not any(w.replace(a + b, b + a) in group for w in group if a + b in w):
                frozen.append(a + b)
        components = classes(group)
        seen = set()
        records = []
        for g in components:
            flags = {
                "".join(str(int(w.index(a) < w.index(b))) for a, b in frozen) for w in g
            }
            assert len(flags) == 1
            label = flags.pop()
            seen.add(label)
            markers = {"".join(sorted(w[:r])) for w in g}
            records.append([len(g), min(g), label, sorted(markers)])
        out.append(
            {"after": r, "pairs": frozen, "values": len(seen), "components": records}
        )
    return out


def audit(k, h, d, g, params):
    _, original, peak = walks(k, h, d, g, params, False)
    assert set(original) == {"AaBb", "BbAa"}
    m, extra, p = walks(k, h, d, g, params, True)
    base = next(iter(original.values()))[-1]
    end = next(iter(extra.values()))[-1]
    assert end == (k, base[1] | {770323}, base[2])
    assert s.ledger([m[z] for z in "DCcd"]) == {}
    # Read the complete debt multiset after r instructions.
    results = []
    for r in range(9):
        fibers = defaultdict(set)
        for word, path in extra.items():
            fibers[path[r][2]].add(word)
        gains = 0
        sizes = []
        for group in fibers.values():
            parts = classes(group)
            sizes.extend(map(len, parts))
            gains += sum(
                any(z.index("A") < z.index("B") for z in v)
                and any(z.index("A") > z.index("B") for z in v)
                for v in parts
            )
        results.append(
            [r, len(fibers), len(sizes), gains, sorted(Counter(sizes).items())]
        )
    order = ["DCAaBbcd", "DCABabcd", "DCBAabcd", "DCBAbacd", "DCBbAacd"]
    assert set(order) <= extra.keys()
    # Make the three transactions true excursions after the preparatory payment.
    loops = {t: [m[t], (k, 1, m[t][4], m[t][2], m[t][3])] for t in "ABC"}
    root = extra[order[0]][1]
    histories = []
    for route in permutations("ABC"):
        v = root
        cut = []
        for letter in route:
            for z in loops[letter]:
                v = take(params[2], v, z)
                assert v is not None and v[0] == k
                cut.append(v[2])
            assert v == root
        histories.append(cut)
    return {
        "ordinary_peak": peak,
        "new_peak": p,
        "accepted": len(extra),
        "groups": results,
        "route": order,
        "journeys": journeys(loops, root, params[2]),
        "separations": separations(extra),
        "debts": [list(z) for z in histories[0]],
        "matches": [
            sum(y == x for y in row)
            for x, row in zip(histories[0], zip(*histories, strict=True), strict=True)
        ],
    }


def run(times, inputs):
    result = []
    trial = None
    for key, k, j, h, d, g, params in cases():
        states = exterior(k, h, d, g, params)
        assert not states[-1]
        _, legal, _ = walks(k, h, d, g, params, False)
        assert set(legal) == {"AaBb", "BbAa"}
        result.append([key, k, j, *states])
        if key == 539:
            trial = audit(k, h, d, g, params)
    assert len(result) == 10 and trial
    return {"competitions": result, "trial": trial}

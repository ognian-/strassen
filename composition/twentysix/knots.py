"""Knot panels and paid planar recovery."""

from .. import knot_pilot as pilot
from ..knot_pilot import (
    IDENTITY,
    GENERATORS,
    mul,
    histories,
    observe,
    matrix,
    inv,
    closure,
)
from .. import planar_pilot as planar
from ..retention_pilot import distances
from ..route_words import magnus
from .projectors import solve
from functools import cache
from math import isqrt
from math import gcd
from collections import Counter
import itertools as it


def suff(n):
    seen = {IDENTITY: ""}
    q = [IDENTITY]
    v = []
    for t in range(n):
        a = []
        for r in q:
            for s in "aAbB":
                m = mul(r, GENERATORS[s])
                if m not in seen:
                    seen[m] = seen[r] + s
                    if (m[0] + m[3]) % 2:
                        v.append((seen[m], m))
                    a.append(m)
        q = a
    return v


def det(p, q, r):
    a, b, c = p
    d, e, f = q
    g, h, i = r
    return a * (e * i - f * h) + b * (f * g - d * i) + c * (d * h - e * g)


def probes(panel):
    return [(a, c, b, d) for a, b, c, d in panel]


def proof(panel):
    rows = probes(panel)
    v = [(-1) ** i * det(*(r[:i] + r[i + 1 :] for r in rows)) for i in range(4)]
    d = gcd(*v)
    aux = [
        det(*[(a[i], a[j], 2) for a in rows]) for i, j in it.combinations(range(4), 2)
    ]
    if not d or (v[0] + v[3]) // d % 2 == 0 or all(x % d == 0 for x in aux):
        return
    return dict(kernel=[x // d for x in v], divisor=d, augmented=aux)


def decode(readings, panel, allow_invalid=False):
    rows = probes(panel)

    def det2(m):
        return m[0] * m[3] - m[1] * m[2]

    for free in range(4):
        t = [r[:free] + r[free + 1 :] for r in rows]
        d = det(*t)
        if d:
            break
    else:
        raise ValueError("dependent")

    def cramer(rhs, last):
        v = [
            det(*(r[:i] + (y,) + r[i + 1 :] for y, r in zip(rhs, t))) for i in range(3)
        ]
        v.insert(free, last * d)
        return v

    v = cramer([-r[free] for r in rows], 1)
    output = set()
    for signs in it.product([1, -1], repeat=3):
        rhs = [2 - s * y for s, y in zip(signs, readings)]
        u = cramer(rhs, 0)
        a, c = det2(v), det2(u) - d * d
        b = det2([x + y for x, y in zip(u, v)]) - a - c - d * d
        discr = b * b - 4 * a * c
        if discr < 0 or isqrt(discr) ** 2 != discr:
            continue
        if a:
            ts = [(-b + e * isqrt(discr)) // (2 * a) for e in (1, -1)]
        else:
            # A whole line on the determinant quadric cannot contain a pure
            # solution for these panels, by the odd-trace kernel argument.
            ts = [-c // b] if b else []
        for z in ts:
            w = [x + z * y for x, y in zip(u, v)]
            if any(j % d for j in w):
                continue
            m = tuple(j // d for j in w)
            if (
                det2(m) == 1
                and tuple(j % 2 for j in m) == IDENTITY
                and observe(m, panel) == readings
            ):
                output.add(m)
    if not output and allow_invalid:
        return None
    assert len(output) == 1
    return output.pop()


def panels():
    words, ks = zip(*suff(4))
    samples = list(histories(4))
    v = [observe(m, ks) for w, m in samples]
    conflicts = {}
    proved = set()
    unresolved = set()
    for ids in it.combinations(range(len(ks)), 3):
        seen = {}
        for i, row in enumerate(v):
            r = tuple(row[j] for j in ids)
            if r in seen:
                conflicts[ids] = [samples[seen[r]][0], samples[i][0], r]
                break
            seen[r] = i
        else:
            if proof([ks[j] for j in ids]):
                proved.add(ids)
            else:
                unresolved.add(ids)
    hist = Counter()
    lower = set()
    opened = []
    optimal = []
    for ids in it.combinations(range(len(ks)), 4):
        cost = sum(len(words[i]) for i in ids)
        bad = next((x for x in it.combinations(ids, 3) if x in conflicts), None)
        if cost < 14:
            assert bad
            lower.add(bad)
        status = (
            "collision"
            if bad
            else "open"
            if any(x in unresolved for x in it.combinations(ids, 3))
            else "certified"
        )
        hist[cost, status] += 1
        if status == "open":
            opened.append(ids)
        if status == "certified" and cost == 14:
            optimal.append(ids)
    win = ("Ab", "aBAA", "aBBB", "ABaa")
    triples = []
    for group in it.combinations(win, 3):
        panel = tuple(map(matrix, group))
        q = proof(panel)
        assert q
        seen = set()
        for i, (_, m) in enumerate(histories(7)):
            r = observe(m, panel)
            assert r not in seen
            seen.add(r)
            if i < 322:
                assert decode(r, panel) == m
        triples.append([group, q, len(seen)])
    return dict(
        probes=words,
        optimal=optimal,
        extension=classify(words, ks, opened),
        counts=sorted(hist.items()),
        collisions=[[ids, *conflicts[ids]] for ids in sorted(lower)],
        winner=win,
        triples=triples,
    )


def cofactor(w, n):
    t = [[int(i == j) for j in range(n)] for i in range(n)]
    for s in w:
        i = "abc".index(s.lower())
        for row in t:
            x, y = row[i : i + 2]
            row[i : i + 2] = [2 * x + y, -x] if s.islower() else [-y, x + 2 * y]
    a = [[int(i == j) - t[i][j] for j in range(n - 1)] for i in range(n - 1)]
    return abs(det(*a) if n == 4 else a[0][0] * a[1][1] - a[1][0] * a[0][1])


def descent():
    w = (1, 2, -1, -2)

    def art(s):
        return "".join({1: "aa", 2: "bb", -1: "AA", -2: "BB"}[i] for i in s)

    def loss(a, b):
        x, y = magnus(a, 5), magnus(b, 5)
        return min(
            (
                [len(k), k, x.get(k, 0), y.get(k, 0)]
                for k in x.keys() | y.keys()
                if x.get(k) != y.get(k)
            ),
            default=None,
        )

    a = art(w)
    m = matrix(a)
    out = {}
    for word, t in [
        ("a", (1, -2, -1, -1, 1, 2)),
        ("ab", (2, -2, -1, -2, 1, 2)),
        ("aa", (1, *w, -1)),
    ]:
        p = matrix(word)
        assert matrix(art(t)) == mul(mul(p, m), inv(p))
        out[word] = [t, loss(w, t)]
    assert matrix("aba") == matrix("bab")
    marked = []
    for s in (a, a + "ba", "aba", "bab", "aabb", "bbaa"):
        d = closure(matrix(s))
        assert cofactor(s, 3) == cofactor(s + "c", 4) == cofactor(s + "C", 4) == d
        marked.append([s, d])
    # Regular C2 action. Test the unit and the two-step flip on each basis vector.
    count = 0
    for x, y, z, g in it.product(range(2), repeat=4):
        flip = lambda u, v: (v, u)
        assert flip(x, (y, z)) == ((y, z), x)
        b, c = flip(x, y)
        d, e = flip(c, z)
        assert ((b, d), e) == flip(x, (y, z))
        assert flip(x ^ g, y ^ g) == (b ^ g, c ^ g) and flip(x, ()) == ((), x)
        assert flip(x, y ^ g) == (b ^ g, c) and flip(x ^ g, y) == (b, c ^ g)
        count += 1
    return dict(
        basing=out,
        relation=loss((1, 2, 1), (2, 1, 2)),
        cyclic=loss((1, 2), (2, 1)),
        stabilizations=marked,
        coherence=count,
    )


def route(graph, support):
    src, tgt = support[:10], support[10:]
    ds = [distances(graph, t) for t in tgt]

    @cache
    def best(i, mask):
        if not mask:
            return (0, 1, ())
        turns = []
        for j, t in enumerate(tgt):
            if mask >> j & 1 and src[i] in ds[j]:
                r = best(i + 1, mask ^ (1 << j))
                if r:
                    turns.append((r[0] + ds[j][src[i]], r[1], (j, *r[2])))
        if turns:
            val = min(turns)[0]
            return val, sum(n for d, n, _ in turns if d == val), min(turns)[2]

    answer = best(0, 1023)
    if not answer:
        return dict(
            unreachable=[
                [s, sum(1 << j for j, x in enumerate(ds) if s in x)] for s in src
            ]
        )
    cost, n, assignment = answer
    paths = []
    for s, j in zip(src, assignment):
        p = [s]
        while p[-1] != tgt[j]:
            p.append(min(v for v in graph[p[-1]] if ds[j][v] == ds[j][p[-1]] - 1))
        paths.append(p)
    assert sum(len(p) - 1 for p in paths) == cost
    return dict(cost=cost, assignments=n, paths=paths)


def sector(pairs, bits, support):
    graph = [set() for _ in bits]
    forest = []
    for u, v in sorted(pairs):
        if v not in distances(graph, u):
            forest.append((u, v))
        graph[u].add(v)
        graph[v].add(u)
    d = len(forest)
    # Choose independent output readings on the actual input edge basis,
    # then complete them with unit measurements of input coefficients.
    rows = [
        sum(((bits[u] ^ bits[v]) >> i & 1) << j for j, (u, v) in enumerate(forest))
        for i in range(len(bits) - 1)
    ]
    piv = {}
    ids = []
    for i, x in enumerate(rows + [1 << j for j in range(d)]):
        a = 1 << len(ids)
        while x:
            k = x.bit_length() - 1
            if k not in piv:
                piv[k] = x, a
                ids.append(i)
                break
            v, b = piv[k]
            x, a = x ^ v, a ^ b
    assert len(piv) == d
    inverse = []
    for i in range(d):
        x, a = piv[i]
        x ^= 1 << i
        while x:
            v, b = piv[x.bit_length() - 1]
            x, a = x ^ v, a ^ b
        inverse.append(a)
    for i in range(d):
        y = sum(
            (((rows[h] if h < len(rows) else 1 << (h - len(rows))) >> i) & 1) << j
            for j, h in enumerate(ids)
        )
        assert (
            sum(((y & r).bit_count() % 2) << j for j, r in enumerate(inverse)) == 1 << i
        )
    r = sum(i < len(rows) for i in ids)
    comps = {tuple(sorted(distances(graph, i))) for i in support}
    return dict(
        forest=forest,
        measurements=ids,
        inverse=inverse,
        rank=r,
        local=d - r,
        tensor=[r * r, d * d],
        components=sorted([sorted(set(support) & set(c)) for c in comps]),
        travel=route(graph, support),
    )


def run(times, inputs):
    graph = planar.planar()
    bits = [0] + planar.binary_rows(planar.centered(planar.loop_rows(6)))
    spans = {
        k: sector(v, bits, graph["kernel"]["support"])
        for k, v in planar.edges(6).items()
    }
    return dict(
        projectors=[solve(5, 2), solve(8, 3)],
        heights=planar.arithmetic(),
        graph=graph,
        spans=spans,
        controls=pilot.run(),
        descent=descent(),
        panel=panels(),
    )


def pure_word(m):
    """Euclidean descent on an odd/even first column by even shears."""
    a, b, c, d = m
    assert a * d - b * c == 1 and tuple(x % 2 for x in m) == IDENTITY
    prefix = ""
    while c:
        if abs(a) > abs(c):
            s = "X" if a * c > 0 else "x"
        else:
            s = "y" if a * c > 0 else "Y"
        prefix += s.swapcase()
        a, b, c, d = mul(pilot.PURE[s], (a, b, c, d))
    w = ("z" if a < 0 else "") + prefix + ("x" if a * b >= 0 else "X") * (abs(b) // 2)
    result = IDENTITY
    for s in w:
        result = mul(result, pilot.PURE[s] if s != "z" else matrix(pilot.Z))
    assert result == m
    return w


def classify(words, ks, open_sets):
    # Post hoc search by matrix height. Only actual collisions reject a triple.
    found = {}
    initial = len(open_sets)
    rounds = []
    for bound in (20, 50, 100):
        checked = set()
        if not open_sets:
            break
        vals = []
        for a in range(1 - bound, bound, 2):
            for b in range(-bound, bound + 1, 2):
                for c in range(-bound, bound + 1, 2):
                    d, r = divmod(1 + b * c, a)
                    if not r and abs(d) <= bound:
                        vals.append((a, b, c, d))
        table = list(zip(*(observe(v, ks) for v in vals)))
        for ids in open_sets:
            for t in it.combinations(ids, 3):
                if t in found:
                    break
                if t in checked or proof([ks[i] for i in t]):
                    continue
                checked.add(t)
                seen = {}
                for j, s in enumerate(zip(*(table[i] for i in t))):
                    if s in seen:
                        x, y = vals[seen[s]], vals[j]
                        assert x != y
                        found[t] = [pure_word(x), pure_word(y), s]
                        break
                    seen[s] = j
                if t in found:
                    break
        open_sets = [
            g for g in open_sets if not any(t in found for t in it.combinations(g, 3))
        ]
        rounds.append(
            [
                bound,
                len(vals),
                len(open_sets),
                sum(sum(len(words[j]) for j in g) == 14 for g in open_sets),
            ]
        )
    return dict(
        initial=initial,
        rounds=rounds,
        remaining=open_sets,
        collisions=[[k, *v] for k, v in sorted(found.items())],
    )

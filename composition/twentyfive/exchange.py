"""Short shear tests on path lines and transported attachment bases."""

import json
from collections import Counter
from functools import cache
from itertools import product
from time import perf_counter

from ..campaign23 import ARCHIVE as XXIII
from ..campaign24 import ARCHIVE
from ..twentyfour import exchange as old
from ..twentythree.exchange import add, apply, matrix
from ..twentythree.paths import reader, replace, verify_maps


def basis(rows):
    # Sparse reduced columns with dual pivot coordinates.
    piv = {}
    for col in rows:
        v = col.copy()
        for j, z in piv.items():
            n = v.get(j, 0)
            if n:
                for i, x in z.items():
                    add(v, i, -n * x)
        if not v:
            continue
        j = next(iter(v))
        v = {i: x * pow(v[j], -1, 7) % 7 for i, x in v.items()}
        for z in piv.values():
            n = z.get(j, 0)
            if n:
                for i, x in v.items():
                    add(z, i, -n * x)
        piv[j] = v
    return tuple((i, tuple(sorted(v.items()))) for i, v in piv.items())


def frame(p):
    return [dict(v) for i, v in p], [{i: 1} for i, v in p]


def materialize(p):
    m = [{} for _ in range(old.N)]
    for i, v in p:
        m[i] = dict(v)
    return m


def dual(a):
    rows = [{} for _ in a]
    for j, c in enumerate(a):
        for i, v in c.items():
            rows[i][j] = v
    return rows


def project(q, ai, at):
    return [apply(ai, dict(col)) for j, col in q], [at[j] for j, col in q]


def echelon(a):
    out = []
    piv = []
    for row in a:
        x = tuple(row)
        for k, r in zip(piv, out):
            if x[k]:
                x = tuple((u - v * x[k]) % 7 for u, v in zip(x, r))
        if not any(x):
            continue
        j = next(i for i, v in enumerate(x) if v)
        x = tuple(y * pow(x[j], -1, 7) % 7 for y in x)
        for i, q in enumerate(out):
            if q[j]:
                out[i] = tuple((u - v * q[j]) % 7 for u, v in zip(q, x))
        piv.append(j)
        out.append(x)
    return tuple(r for j, r in sorted(zip(piv, out)))


def support(vectors):
    return echelon(
        [col.get(j, 0) for col in vectors] for j in sorted(set().union(*vectors))
    )


def signature(f, g):
    left_rows = f[0] + g[0]
    r = f[1] + g[1]
    d = tuple(
        tuple(sum(x * v.get(t, 0) for t, x in w.items()) % 7 for w in left_rows)
        for v in r
    )
    return len(f[0]), support(left_rows), d, support(r)


def mm(a, b):
    b = list(zip(*b))
    return tuple(
        tuple(sum(u * v for u, v in zip(row, col)) % 7 for col in b) for row in a
    )


def scaled(x, t):
    return tuple(tuple(u * t % 7 for u in row) for row in x)


@cache
def law(key):
    k, left, d, right = key
    r = len(d)
    p = tuple(tuple(int(i == j < k) for j in range(r)) for i in range(r))
    q = tuple(tuple(int(i == j >= k) for j in range(r)) for i in range(r))
    if any(d[i][j] for i in range(r) for j in range(r) if (i < k) != (j < k)):
        orthogonal = 0
    else:
        orthogonal = r

    def times(x, y):
        return tuple(
            tuple((a + b + c) % 7 for a, b, c in zip(u, v, w))
            for u, v, w in zip(x, y, mm(mm(x, d), y))
        )

    def measure(x):
        return len(echelon(mm(mm(left, x), tuple(zip(*right)))))

    modes = []
    blocks = []
    inv = times(scaled(p, 3), scaled(q, 3))
    for t in (1, 2, 4):
        raw = times(scaled(q, t), scaled(p, t))
        h = times(raw, inv)
        blocks.append(h)
        modes.append([measure(raw), measure(h)])
    if modes[0][1]:
        raise ArithmeticError("cyclic correction")

    # All I+tP and I+tQ here are units. Rotate a character word
    # cyclically before taking rank, by conjugation.
    @cache
    def prefix(word):
        if len(word) == 1:
            return blocks[word[0]]
        return times(blocks[word[-1]], prefix(word[:-1]))

    @cache
    def ranks(word):
        return measure(prefix(word)) if word else 0

    return modes, orthogonal, ranks


@cache
def schedules():
    out = []
    seen = set()

    def necklace(k):
        return min((k[i:] + k[:i] for i in range(len(k))), default=())

    for n in range(1, 7):
        for w in product(old.ALPHABET, repeat=n):
            keys = tuple(
                sorted(
                    necklace(old.schedule(w, i, j))
                    for i, j in product(range(3), repeat=2)
                )
            )
            if keys not in seen:
                out.append((w, keys))
                seen.add(keys)
    return out


@cache
def compare(a, b):
    f, u, left = law(a)
    g, v, right = law(b)
    if f != g:
        return "unequal", None
    if u and u == v:
        return "orthogonal", None
    if a == b:
        return "identical", None
    for w, keys in schedules():
        z = sum(left(k) for k in keys)
        h = sum(right(k) for k in keys)
        if z != h:
            return str(len(w)), [w, z, h]
    return "through6", None


def probes(p, q, M, kind):
    r, s, t, z = M
    P, Q = materialize(p), materialize(q)
    if kind == "coherent":
        Q = old.chain(r, P, r)
        W = old.chain(s, P, z)
    else:
        W = Q
    return old.probe(r, s, r, z, P, Q), old.probe(s, t, z, t, P, W)


def lines(geom, examples, maps):
    read, other = [reader([tuple(e) for e in cols]) for cols in geom["chords"]]
    records = []
    seen = {}
    traces = Counter()
    for i, (m, root, end, cost, k, a, b, p) in enumerate(examples):
        for side, w in enumerate((a, b)):
            edge = w[k - 1 : k + 1]
            raw = read(edge)
            traces[side, bool(raw)] += 1
            q = [
                raw,
                read([geom["mirror"][u] for u in edge]),
                other(edge),
                other([geom["mirror"][u] for u in edge]),
            ]
            # A tree edge can carry no old chord. Its first later chord
            # and the full signed return circuit remain independent tests.
            for j, h in enumerate(q):
                if h:
                    seen.setdefault(tuple(h), (i, "edge", side, j))
            if raw:
                for j, h in enumerate(
                    (
                        replace(raw, maps[0]),
                        replace(raw, maps[1]),
                        replace(replace(raw, maps[0]), maps[1]),
                    )
                ):
                    seen.setdefault(tuple(h), (i, "based", side, j + 1))
            for j, F in enumerate([read, other]):
                suffix = F(w[k - 1 :])
                if suffix:
                    seen.setdefault((suffix[0],), (i, "next", side, j))
        for j, h in enumerate(p):
            if h:
                seen.setdefault(tuple(h), (i, "loop", 0, j))
    units = set()
    for word, label in seen.items():
        v = matrix([word])[0]
        if v:
            for rev, a in enumerate((v, dict(reversed(v.items())))):
                code = basis([a])
                if code not in units:
                    records.append((word, label, rev, a))
                    units.add(code)
    return records, [[*k, t] for k, t in sorted(traces.items())]


def anchors():
    a = json.loads((ARCHIVE / "paths.json").read_text())["paths"][0][1][0]["escaping"]
    words = {i: w[0] for i, w, x, y in a}
    if set(words) != {13, 14}:
        raise ArithmeticError("anchors")
    result = []
    for labels in ((0,), (13,), (14,), (13, 14)):
        group = [[1, 442, 445]] if labels == (0,) else [words[i] for i in labels]
        for literal in [True] if labels == (0,) else [True, False]:
            vectors = matrix(group)
            if literal:
                vectors = [{i: 1} for v in vectors for i in v]
            if materialize(basis(vectors)) != old.projection(group, literal):
                raise ArithmeticError("prior")
            result.append((labels, literal, vectors))
    return result


def kernel(rows, n):
    reduced = echelon(rows)
    pivots = [next(i for i, v in enumerate(row) if v) for row in reduced]
    for j in range(n):
        if j in pivots:
            continue
        row = [0] * n
        row[j] = 1
        for p, r in zip(pivots, reduced):
            row[p] = -r[j] % 7
        yield row


@cache
def conjugate(a, b):
    # S respects the two slots, D'S=SD, row(L'S)=row(L),
    # and col(SR^t)=col(R'^t). Test a finite list of section
    # combinations in this linear system for invertibility.
    k, L, D, R = a
    h, left_rows, d, r = b
    n = len(D)
    if h != k or n != len(d) or len(L) != len(left_rows) or len(R) != len(r):
        return None
    ids = [(u, v) for u in range(n) for v in range(n) if (u < k) == (v < k)]
    eq = [
        [(d[i][u] * (v == j) - D[v][j] * (i == u)) % 7 for u, v in ids]
        for i, j in product(range(n), repeat=2)
    ]
    for x in kernel(L, n):
        for y in left_rows:
            eq.append([y[u] * x[v] % 7 for u, v in ids])
    for x in kernel(r, n):
        for y in R:
            eq.append([x[u] * y[v] % 7 for u, v in ids])
    vectors = list(kernel(eq, len(ids)))
    if not vectors:
        return None
    from random import Random

    rng = Random(25)
    for trial in range(64):
        cs = [rng.randrange(7) for _ in vectors]
        S = [[0] * n for _ in range(n)]
        for (u, v), z in zip(ids, zip(*vectors)):
            S[u][v] = sum(x * y for x, y in zip(cs, z)) % 7
        if len(echelon(S)) != n:
            continue
        if (
            mm(d, S) != mm(S, D)
            or echelon(mm(left_rows, S)) != L
            or echelon(mm(R, tuple(zip(*S)))) != r
        ):
            raise ArithmeticError("equivalence")
        return S
    return None


def compressed(key):
    # H-I = U X F. Reduce X to A=L X R^t on independent support
    # bases. Since D=F U=R^t C L, two errors compose by A+B+ACB.
    k, L, D, R = key
    n = len(D)

    def piv(a):
        return [next(j for j, t in enumerate(row) if t) for row in a]

    C = [[D[i][j] for j in piv(L)] for i in piv(R)]
    if mm(mm(tuple(zip(*R)), C), L) != D:
        raise ArithmeticError("support")

    def proj(lo, hi):
        return tuple(
            tuple(sum(row[q] * col[q] for q in range(lo, hi)) % 7 for col in R)
            for row in L
        )

    P = proj(0, k)
    V = proj(k, n)

    def addition(x, y):
        return tuple(tuple((a + b) % 7 for a, b in zip(u, v)) for u, v in zip(x, y))

    def times(x, y):
        return addition(addition(x, y), mm(mm(x, C), y))

    inv = times(scaled(P, 3), scaled(V, 3))
    H = [times(times(scaled(V, t), scaled(P, t)), inv) for t in (2, 4)]
    left = [mm(h, C) for h in H]

    def push(x, j):
        return addition(H[j], addition(x, mm(left[j], x)))

    return scaled(P, 0), push


def unconstrained(k, second_signature):
    # Post hoc on the four pairs left open after six. Every shorter
    # chronological schedule gives a word in the two free generators.
    from collections import deque

    x, f = compressed(k)
    y, g = compressed(second_signature)
    q = deque([(x, y, ())])
    seen = {(x, y)}
    counts = Counter({0: 1})
    while q:
        x, y, t = q.popleft()
        for i in range(2):
            a, b = f(x, i), g(y, i)
            if (a, b) not in seen:
                seen.add((a, b))
                s = t + (i + 1,)
                counts[len(s)] += 1
                u, v = len(echelon(a)), len(echelon(b))
                if u != v:
                    return s, u, v, list(counts.values())
                q.append((a, b, s))
    raise ArithmeticError("no separation")


def late(k, second_signature):
    s, u, v, counts = unconstrained(k, second_signature)
    # The first unconstrained word is physically impossible. These two
    # candidates found by excluding isolated interior letters attain its length.
    if not any(a == c != b for a, b, c in zip(s, s[1:], s[2:])):
        raise ArithmeticError("free word")
    word = {7: (1, 2, -1, 2, 1, 1, 2), 28: (1,) * 19 + (2, -1, 2, -1, 2, 1, 1, 1, 1)}[
        len(s)
    ]
    modes = [old.schedule(word, i, j) for i, j in product(range(3), repeat=2)]
    values = [[law(h)[2](t) for t in modes] for h in (k, second_signature)]
    a, b = map(sum, values)
    if (
        a == b
        or len(word) != len(s)
        or [law(h)[2](s) for h in (k, second_signature)] != [u, v]
    ):
        raise ArithmeticError("lower")
    return [word, a, b], [s, u, v, counts, modes, values]


def run(times, inputs):
    law.cache_clear()
    compare.cache_clear()
    started = perf_counter()
    geom = json.loads((XXIII / "paths.json").read_text())["geometry"]
    maps = [[tuple(w) for w in q] for q in geom["maps"]]
    verify_maps(maps)
    r, s, t, z = M = tuple(map(matrix, maps))
    if old.chain(s, r) != old.chain(t, s):
        raise ArithmeticError("intertwiner")
    examples = json.loads((inputs / "paths.json").read_text())["examples"]
    candidates, edges = lines(geom, examples, maps)
    initial = anchors()
    rt, st = map(dual, (r, s))
    controls = []
    for n in (0, 1):
        p = basis(initial[n][2])
        f, g = probes(p, p, M, "fixed")
        h = old.compare(f, g)
        controls.append([h["first"], [f[0]["swap"], g[0]["swap"]]])
        if controls[0][1] != [36, 38]:
            raise ArithmeticError("swap")
    if controls[1][0] != [(1, 1), 18, 15]:
        raise ArithmeticError("square")
    times["controls"] = perf_counter() - started
    started = perf_counter()
    counts = Counter()
    visited = set()
    common = Counter()
    representatives = {}
    lineages = []
    summaries = Counter()
    conjugacies = {}
    delayed = {}

    def record(label, p, q, origin):
        if (p, q) in visited:
            return
        visited.add((p, q))
        f = frame(p)
        k = signature(f, project(q, r, rt))
        second_signature = signature(f, project(q, z, st))
        category, first = compare(k, second_signature)
        summaries[where[1], category] += 1
        if category == "through6":
            C = conjugate(k, second_signature)
            if C:
                conjugacies.setdefault((k, second_signature), [origin, label, C])
                category = "intertwined"
            else:
                if (k, second_signature) not in delayed:
                    w, proof = late(k, second_signature)
                    delayed[k, second_signature] = [w, proof, []]
                    representatives["late" + str(len(delayed))] = [
                        label,
                        origin,
                        p,
                        q,
                        k,
                        second_signature,
                        w,
                    ]
                first, _, cases = delayed[k, second_signature]
                cases.append([origin, label])
                category = str(len(first[0]))

        counts[label, category] += 1
        if category in ("3", "6"):
            if label == "both":
                representatives.setdefault(
                    category + "equal",
                    [label, origin, p, q, k, second_signature, first],
                )
            if where[1] == "edge":
                representatives.setdefault(
                    category + "edge", [label, origin, p, q, k, second_signature, first]
                )
            if origin[1] in (2, 4, 6):
                representatives.setdefault(
                    category + "signed",
                    [label, origin, p, q, k, second_signature, first],
                )

        # The coherent conjugates always have V=P at both placements.
        common[len(p)] += 1
        if category not in representatives:
            representatives[category] = [
                label,
                origin,
                p,
                q,
                k,
                second_signature,
                first,
            ]

    for i, (word, where, rev, col) in enumerate(candidates):
        line = basis([col])
        lineages.append([word, where, rev])
        record("alone", line, line, [i, -1])
        for j, (labels, literal, vectors) in enumerate(initial):
            p = basis(vectors)
            enlarged = basis([*vectors, col])
            for tag, u, v in [
                ("both", enlarged, enlarged),
                ("second", p, enlarged),
                ("first", enlarged, p),
            ]:
                record(tag, u, v, [i, j])
    times["search"] = perf_counter() - started
    started = perf_counter()
    bills = []
    for category, (tag, where, p, q, k, second_signature, first) in sorted(
        representatives.items()
    ):
        f, g = probes(p, q, M, "fixed")
        if f[0]["modes"] != law(k)[0] or g[0]["modes"] != law(second_signature)[0]:
            raise ArithmeticError("modes")
        if first:
            w, a, b = first
            if (a, b) != (f[1](w), g[1](w)) or [a, b] != [
                old.shear(w, h[2]) for h in (f, g)
            ]:
                raise ArithmeticError("shear")
        bills.append(
            dict(
                category=category,
                tag=tag,
                where=where,
                p=p,
                q=q,
                modes=[f[0]["modes"], g[0]["modes"]],
                first=first,
                swap=[f[0]["swap"], g[0]["swap"]],
            )
        )
    c, d = probes(p, p, M, "coherent")
    if c[2] != d[2]:
        raise ArithmeticError("transport")
    times["verify"] = perf_counter() - started
    return dict(
        control=controls,
        source_count=len(examples),
        edges=edges,
        alphabet=old.ALPHABET,
        schedules=len(schedules()),
        lines=lineages,
        anchors=initial,
        placements=len(visited),
        coherent=common,
        classes=law.cache_info().currsize,
        comparisons=compare.cache_info().currsize,
        records=[[u, v, w] for (u, v), w in sorted(counts.items())],
        bills=bills,
        by_origin=[[*k, v] for k, v in sorted(summaries.items())],
        conjugacies=list(conjugacies.values()),
        late=list(delayed.values()),
    )

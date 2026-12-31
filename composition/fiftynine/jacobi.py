"""Finite Jacobi normalization, moving cuts and paid calibration."""

import json
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product

from ..fiftyseven._framegroup import Group
from ..fiftyseven.orderwords import PAIR
from ._edge import adj, alphabet, determinant, inv, times, word
from ._jacobiplanes import exact
from .closures import SITE, matrix

REQUIRES = ("colourcheck",)


def mv(A, v, p):
    a, b, c, d = A
    q, k = v
    return ((a * q + b * k) % p, (c * q + d * k) % p)


def area(M, v, p):
    a, b, c, d = M
    D = (1 - a, -b, -c, 1 - d)
    u, h = mv(adj(D), v, p)
    q, k = v
    return (q * h - k * u) * pow(2 * determinant(D), -1, p) % p


def kernel(M, p):
    """Check all magnitudes and all in-support phases against a finite kernel."""
    r = range(p)
    M = tuple(x % p for x in M)
    a, b, c, d = M
    assert determinant(M) % p == 1
    half = pow(2, -1, p)
    if b:

        def entry(x, y):
            return (2 * x * y - d * x * x - a * y * y) * pow(2 * b, -1, p) % p

        scale = p
    else:

        def entry(x, y):
            if (x - a * y) % p == 0:
                return -c * a * y * y * half % p

        scale = 1
    # Basis generators imply all Weyl relations with the symmetric cocycle.
    for q, k in ((1, 0), (0, 1)):
        u, h = mv(M, (q, k), p)
        for x, y in product(r, repeat=2):
            l, t = entry(x, y - q), entry(x + u, y)
            assert (l is None) == (t is None)
            assert (
                l is None or not (l + k * (y - half * q) - t - h * (x + half * u)) % p
            )
    count = 0
    support = Counter()
    for x, y in product(r, repeat=2):
        u, h = mv(M, (x, y), p)
        support[(x - u) % p, (y - h) % p] += 1
    for q, k in product(r, repeat=2):
        key = q, k
        exps = [
            (k * (x + q * half) + z) % p
            for x in r
            if (z := entry(x + q, x)) is not None
        ]
        if key == (0, 0):
            base = exps
        sq = Counter((x - y) % p for x, y in product(exps, repeat=2))
        assert len({sq[t] for t in range(1, p)}) == 1
        assert sq[0] - sq[1] == scale * support[key]
        if support[key]:
            count += 1
            if len(support) == p * p:
                h = area(M, key, p)
                assert Counter((x + h) % p for x in base) == Counter(exps)
    return [M, support[0, 0], count]


def readings(rows, p):
    """Minimum fixed panel under a shared unknown character and jump controls."""
    # Rows are histories, columns are instrument settings. Unknown origin
    # or travel direction is a nuisance, the first tag is the decision.
    gains = {}
    for mode in ("known", "shared", "fresh"):
        if mode == "fresh":
            tags = {}
            if any(tags.setdefault(tuple(map(bool, r)), t) != t for t, r in rows):
                gains[mode] = None
                continue
        for k in range(1, len(rows[0][1]) + 1):
            wins = []
            for choice in combinations(range(len(rows[0][1])), k):
                tags = {}
                for tag, r in rows:
                    vals = tuple(r[i] for i in choice)
                    if mode == "fresh":
                        sig = tuple(bool(x) for x in vals)
                    elif mode == "shared":
                        u = next((x for x in vals if x), 1)
                        sig = tuple(x * pow(u, -1, p) % p for x in vals)
                    else:
                        sig = vals
                    if tags.setdefault(sig, tag) != tag:
                        break
                else:
                    wins.append(choice)
            if wins:
                gains[mode] = [k, len(wins), wins[0]]
                break
            if mode == "fresh" and all(all(row) for _, row in rows):
                break
        else:
            gains[mode] = None
        gains.setdefault(mode, None)
    if gains["shared"][0] == 3:
        # A first exponent can be zero or nonzero. After any nonzero
        # reply the common scalar is fixed separately on each hypothesis.
        adaptive = []
        for i in range(len(rows[0][1])):
            decisions = []
            for yes in (0, 1):
                keep = [(t, r) for t, r in rows if bool(r[i]) == yes]
                good = []
                for j in range(len(rows[0][1])):
                    labels = {}
                    for t, r in keep:
                        key = r[j] * pow(r[i], -1, p) % p if yes else bool(r[j])
                        if labels.setdefault(key, t) != t:
                            break
                    else:
                        good.append(j)
                decisions.append(good)
            if all(decisions):
                adaptive.append([i, decisions[0][0], decisions[1][0]])
        gains["adaptive_two"] = adaptive
    return gains


def quartet(inputs):
    items = json.loads((inputs / "colourcheck.json").read_text())["quartet"]["readings"]
    data = []
    for p in (7, 11, 13):
        controls = []
        vals = []
        for i, (w, *_) in enumerate(items):
            M = matrix(w)
            assert len(w) == 202 and determinant(M) == 1
            trial = kernel(M, p)
            if p == 13:
                a, b, c, d = trial[0]
                s = [0, 11, 9, 7][i]
                assert (a, b, c, d) == (
                    9 * s % 13,
                    (10 + 6 * s - 9 * s * s) % 13,
                    9,
                    (6 - 9 * s) % 13,
                )
                assert all(area(M, v, p) for v in product(range(p), repeat=2) if any(v))
                vals.append([area(M, v, p) for v in ((1, 0), (1, 2))])
            else:
                bit = i // 2 if p == 7 else i % 2
                assert trial[1] == p ** (2 - bit)
            controls.append(trial)
        data.append([p, controls])
    assert vals == [[7, 4], [7, 10], [7, 6], [7, 5]]
    directions = [(1, 0)] + [(s, 1) for s in range(13)]
    Q = [[area(r[0], v, 13) for v in directions] for r in data[2][1]]
    # Largest set of directions separating every pair after a shared rescaling,
    # even if all but two directions are lost.
    edges = {
        (i, j)
        for i, j in combinations(range(14), 2)
        if len({r[i] * pow(r[j], -1, 13) % 13 for r in Q}) == 4
    }
    for size in range(2, 15):
        good = [
            A
            for A in combinations(range(14), size)
            if all(e in edges for e in combinations(A, 2))
        ]
        if not good:
            break
        best = [size, len(good), [directions[j] for j in good[0]]]
    return {
        "checks": data,
        "readings": vals,
        "cost": readings(list(enumerate(vals)), 13),
        "compatibility": sorted(edges),
        "robust": best,
    }


def eight():
    L = (1, 1, 1, 2)
    letters = alphabet(L)
    p = 17
    marks = [mv(inv(L), e, p) for e in ((1, 0), (0, 1))]
    links = [times((1, -1, 0, 1), L), times((1, 0, 1, 1), L)]
    cuts = []
    controls = []
    for signs in (SITE, SITE[::-1]):
        h = [letters[1 if x == "+" else -1] for x in reversed(signs)]
        P = word(reversed(h))
        assert (
            determinant(P) == 256
            and determinant(P) % p == 1
            and determinant(P) % 13 != 1
        )
        controls.append([P, kernel(P, 5), kernel(P, p)])
        readings0 = []
        for i in range(8):
            seq = h[i:] + h[:i]
            T = word(reversed(seq))
            S = word(reversed(h[:i]))
            assert times(T, S) == times(S, P)
            assert determinant(S) == 2**i
            values = []
            for k, v in enumerate(marks):
                x = area(T, v, p)
                values.append(x)
                s = 1 if seq[-1] == letters[1] else -1
                new = word([alphabet(links[k])[s], *reversed(seq[:-1])])

                def deficit(U):
                    a, b, c, d = U
                    return (1 - a) * (1 - d) - b * c

                assert deficit(T) == -3500
                assert (deficit(T) - deficit(new)) % p == 2 * deficit(T) * x % p
                assert area(T, mv(S, v, p), p) == pow(2, i, p) * area(P, v, p) % p
                for G in ((1, 1, 0, 1), (0, 1, 1, 0), (2, 0, 0, 1)):
                    U = times(times(G, T), adj(G))
                    V = tuple(z * pow(determinant(G), -1, p) % p for z in U)
                    assert area(V, mv(G, v, p), p) == determinant(G) * x % p
                # Install a residual -e_k in the last physical row of this cut.
                count = 0
                for w in product(range(p), repeat=2):
                    y = w
                    for j, H in enumerate(seq):
                        s = 1 if H == letters[1] else -1
                        z = mv(H, y, p)
                        if j == 7:
                            z = ((z[0] + v[0]) % p, (z[1] + v[1]) % p)
                        A = mv((1, s, -s, 1), y, p)
                        B = mv(L, z, p)
                        assert tuple((B[t] - A[t]) % p for t in (0, 1)) == (
                            j == 7 and k == 0,
                            j == 7 and k == 1,
                        )
                        y = z
                    if y == w:
                        count += 1
                        assert (v[0] * w[1] - v[1] * w[0]) % p == 2 * x % p
                assert count == 1
            # Subdivide one link into ordered factors D and L^-1.
            s = 1 if seq[0] == letters[1] else -1
            assert T == word(reversed([(1, s, -s, 1), inv(L), *seq[1:]]))
            readings0.append(values)
        cuts.append(readings0)
    panels = []
    for origins, signs in (([0], [1]), (range(8), [1]), (range(8), [1, -1])):
        rows = [
            (j, [cuts[j][(i + s * d) % 8][k] for d, k in product(range(8), range(2))])
            for j, i, s in product(range(2), origins, signs)
        ]
        panels.append(readings(rows, p))
    return {
        "cuts": cuts,
        "marks": marks,
        "links": links,
        "controls": controls,
        "panels": panels,
    }


def signed():
    client = Group()
    frames = [client.frame(client.words.index(a)) for a in ("BC", "CB")]
    orbit = client.orbit(frames)
    assert len(orbit) == 48

    def read(F, n):
        def power(f, w):
            k = client.read(f, w)
            for _ in range(n):
                k = client.times[k][k]
            return client.tr[k]

        return tuple(tuple(power(f, w) for f in F) for w in PAIR)

    signatures = Counter(read(F, 0) for F in orbit)
    assert len(signatures) == 6 and set(signatures.values()) == {8}
    assert all(
        read(F, 2) == ((7, 7), (7, 7)) or read(F, 2)[0] == read(F, 2)[1] for F in orbit
    )
    path = sorted({x for v in signatures for x in v})
    assert sorted(permutations(path, 2)) == sorted(signatures)
    mid = next(
        u
        for u in path
        if all(any(v != u and u[i] == v[i] for v in path) for i in [0, 1])
    )
    examples = {}
    for F, g in orbit.items():
        a, b = read(F, 0)
        if a == mid:
            t = next(i for i in (0, 1) if b[i] == a[i])
            examples.setdefault(t, [a, b, g])
    controls = []
    for g in client.gen:
        changes = Counter()
        for F in orbit:
            a = read(F, 0)
            b = read(tuple(client.action(f, g) for f in F), 0)
            changes[a, b] += 1
        perm = {}
        for a, b in changes:
            for x, y in zip(a, b, strict=True):
                perm.setdefault(x, set()).add(y)
        controls.append(
            [
                g,
                len(changes),
                sum(w for (a, b), w in changes.items() if a != b),
                [sorted(path.index(y) for y in perm[x]) for x in path],
            ]
        )
    assert len(examples) == 2
    return {"misses": sorted(examples.items()), "changes": controls, "game": damage()}


def damage():
    """Equal vs unequal client. Actions select one coordinate per reply."""

    def solve(s, e):
        @cache
        def game(cost, eq, depth):
            if eq > e or min(cost) > e:
                return True
            if depth == 0:
                return False
            for query in (0, 1):
                for answer in (0, 1):
                    advance = []
                    for d in range(s + 1):
                        for j in (0, 1):
                            old = cost[2 * d + j]
                            if d:
                                old = min(old, cost[2 * d - 1 - j])
                            advance.append(
                                min(e + 1, old + int(answer != (query != j)))
                            )
                    if not game(tuple(advance), eq + answer, depth - 1):
                        break
                else:
                    return True
            return False

        start = (0, 0) + (e + 1,) * (2 * s)
        return next(d for d in range(2 + 4 * e + s + 1) if game(start, 0, d))

    return [[s, e, solve(s, e)] for s, e in product(range(4), range(3))]


def run(times, inputs):
    return {
        "planes": exact(),
        "quartet": quartet(inputs),
        "eight": eight(),
        "signed": signed(),
    }

"""Full partition contrasts, integral recovery and cyclically labeled primitive tests."""

import hashlib
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path

from . import release

ARCHIVE = Path(__file__).resolve().parents[3] / "artifacts"
FILES = {
    "campaign55/oddmotion.json": "f851c46c247647d33b2a2f4f25ba9ca2ab66415c316eec81ee771919dc835043",
    "campaign56/physicalodd.json": "318b822c877e3d4887dfea9f59b85b540759e76a66679043d29b79769c51d319",
}


def archived(name):
    raw = (ARCHIVE / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == FILES[name]
    return json.loads(raw)


def bits(x):
    while x:
        b = x & -x
        yield b
        x ^= b


def masks(n, d):
    for sites in combinations(range(n), d):
        yield sum(1 << j for j in sites)


def partitions(n):
    if n == 0:
        yield ()
        return
    bit = 1 << (n - 1)
    for p in partitions(n - 1):
        yield p + (bit,)
        for i, b in enumerate(p):
            yield p[:i] + (b | bit,) + p[i + 1 :]


def signed_parts(p):
    terms = [(0, 1)]
    for b in p:
        terms = [(x, -a) for x, a in terms] + [(x | b, a) for x, a in terms]
    return terms


def contrast(f, p):
    return sum(a * f[s] for s, a in signed_parts(p))


def encode(f):
    n = len(f).bit_length() - 1
    assert n > 0 and len(f) == 1 << n
    x = len(f) - 1
    o = 1 << (n - 1)
    small = [f[0], f[x], *(f[b] for b in bits(o - 1))]
    cuts = {a: contrast(f, (a, x ^ a)) for a in range(1, o)}
    triples = {
        a: contrast(f, (a & -a, a ^ (a & -a), x ^ a))
        for a in range(1, o)
        if a.bit_count() > 1
    }
    return small, cuts, triples


def decode(small, cuts, triples, precision=None):
    """Raise precision by one at two on input when a residue class is desired."""
    n = len(small) - 1
    x = (1 << n) - 1
    o = 1 << (n - 1)
    f = [0] * (x + 1)
    f[0], f[x] = small[:2]
    for a in range(1, o):
        i = a & -a
        j = a ^ i
        if not j:
            f[a] = small[1 + i.bit_length()]
        else:
            t = triples[a] - cuts[i] - cuts[j] + cuts[a]
            if t % 2:
                raise ValueError(f"inconsistent triple for {a}")
            f[a] = f[i] + f[j] - f[0] - t // 2
        f[x ^ a] = f[0] + f[x] - f[a] - cuts[a]
    if precision is None:
        return f
    return [v % precision for v in f]


def check_table(f):
    s, c, t = encode(f)
    assert len(s) + len(c) + len(t) == len(f)
    assert decode(s, c, t) == f
    for M in (2, 4, 9, 16):
        mod = M if M % 2 else 2 * M
        u = {j: z % mod for j, z in c.items()}
        w = {j: z % mod for j, z in t.items()}
        if M % 2:
            for a, t0 in w.items():
                b = a & -a
                w[a] += M * ((t0 - u[b] - u[a ^ b] + u[a]) % 2)
        assert decode([v % M for v in s], u, w, M) == [v % M for v in f]


def transversal(n, d, a):
    x = (1 << n) - 1
    o = 1 << (n - 1)

    def read(p):
        return sum(t for s, t in a.items() if all(s & b for b in p))

    pivots = {u: read((*bits(u), x ^ u)) for u in masks(n - 1, d - 1)}
    out = {}
    for s in masks(n - 1, d):
        i, j, *tail = bits(s)
        val = pivots[s ^ i] + pivots[s ^ j] - read((*tail, i | j, x ^ s))
        assert not val % 2
        out[s] = val // 2
    for u, v in pivots.items():
        out[u | o] = v - sum(out[u | j] for j in bits((o - 1) ^ u))
    assert out == a
    return len(pivots), len(out) - len(pivots)


def general():
    records = []
    for n in range(1, 8):
        x = (1 << n) - 1
        test = [((z**3 + x * z * z + 17 * z + 5) % 97) - 34 for z in range(x + 1)]
        check_table(test)
        c = Counter()
        for p in partitions(n):
            k = len(p)
            c[k] += 1
            if k < 2:
                continue
            terms = dict(signed_parts(p))
            # The complement columns of every row have the same parity.
            assert all((v - terms[s ^ x]) % 2 == 0 for s, v in terms.items())
            assert sum(terms.values()) == 0
            assert not any(sum(v for s, v in terms.items() if s & b) for b in bits(x))
            # The vector on k-subsets reduces to a sum of star rows modulo 2.
            stars = [0]
            for b in p[:-1]:
                stars = [s | j for s in stars for j in bits(b)]
            hits = Counter(s | b for s in stars for b in bits(x ^ s))
            assert {s for s, v in hits.items() if v % 2} == {
                s for s in masks(n, k) if all(s & b for b in p)
            }
        rec = {}
        for d in range(2, n + 1):
            coeffs = {a: test[a] for a in masks(n, d)}
            r, s = transversal(n, d, coeffs)
            assert (r, s) == (comb(n - 1, d - 1), comb(n - 1, d))
            rec[str(d)] = [c[d], r, s]
        records.append(
            {
                "sites": n,
                "partitions": sum(c.values()),
                "transversal_rows_ones_twos": rec,
            }
        )
    assert sum(r["partitions"] for r in records) == 1155
    for n in range(8, 13):
        check_table([u**7 - 19 * u + 37 for u in range(1 << n)])
    return records


def rotate(x, n, r=1):
    r %= n
    return ((x << r) | (x >> (n - r))) & ((1 << n) - 1)


def reverse(x, n):
    return sum(1 << (n - b.bit_length()) for b in bits(x))


def switches(x, n):
    return (x ^ rotate(x, n)).bit_count()


@lru_cache(None)
def diagrams(m):
    if not m:
        return ((),)
    return tuple(
        ((0, 2 * j + 1),)
        + tuple((a + 1, b + 1) for a, b in u)
        + tuple((a + 2 * j + 2, b + 2 * j + 2) for a, b in v)
        for j in range(m)
        for u in diagrams(j)
        for v in diagrams(m - 1 - j)
    )


def orbit(D):
    n = 2 * len(D)
    coeff = {}
    allowed = True
    for rev in (0, 1):
        for r in range(n):
            p = [(r + (-1 - i if rev else i)) % n for i in range(n)]
            z = tuple((p[a], p[b]) for a, b in D)
            a = tuple(sorted((min(i, j), max(i, j)) for i, j in z))
            sign = (-1) ** (rev + sum(i > j for i, j in z))
            if coeff.setdefault(a, sign) != sign:
                allowed = False
    return allowed, coeff


def polynomial(D):
    g = {0: 1}
    for l, r in D:
        g = {x | (1 << i): c * a for x, c in g.items() for i, a in ((l, 1), (r, -1))}
    return g


def primitive(g):
    counts = Counter()
    for x, c in g.items():
        for b in bits(x):
            counts[x ^ b] += c
    return not any(counts.values())


def columns(m, odd=True):
    used = set()
    n = 2 * m
    x = (1 << n) - 1
    entries = {}
    for D in diagrams(m):
        if D in used:
            continue
        if odd:
            ok, o = orbit(D)
            used.update(o)
            if not ok:
                continue
        else:
            o = {D: 1}
        h = Counter()
        for E, a in o.items():
            for s, t in polynomial(E).items():
                h[s] += a * t
        p = min(tuple(i for i, j in E) for E in o)
        u = sum(1 << i for i in p)
        assert p not in entries and abs(h[u]) == 1
        f = {s: t * h[u] for s, t in h.items() if t}
        assert primitive(f)
        assert all(f[x ^ s] == (-1) ** m * t for s, t in f.items())
        if odd:
            assert all(f[rotate(s, n)] == t == -f[reverse(s, n)] for s, t in f.items())
        entries[p] = f
    labels = sorted(entries)
    pivots = [sum(1 << i for i in p) for p in labels]
    basis = [entries[p] for p in labels]
    for i, f in enumerate(basis):
        assert f[pivots[i]] == 1 and all(not f.get(z, 0) for z in pivots[:i])
    return pivots, basis


def hit(f, p):
    return sum(t for s, t in f.items() if all(s & j for j in p))


def central(f, p):
    """Valid on the middle primitive sector only."""
    return sum(t * f.get(s, 0) for s, t in signed_parts(p))


def decoder(s, n):
    tail = ((1 << n) - 1) ^ s
    if n % 4 == 0:
        return (s, tail)
    a = s & ~rotate(s, n)
    b = a & -a
    while new := s & rotate(b, n) & ~b:
        b |= new
    if b == s:
        b = s & -s
    return b, s ^ b, tail


def reduce_rows(rows):
    """Integral unit elimination with row witnesses, until unit pivots are exhausted."""
    bank = {}
    stage = []
    failures = []
    for cost, batch in rows:
        awaiting = {}
        for s, w in batch:
            z = list(w)
            for i, f in bank.values():
                v = z[i]
                if v:
                    z = [a - v * b for a, b in zip(z, f, strict=True)]
            if any(z):
                awaiting[s] = z
        while awaiting:
            unit = next(
                (
                    (s, i)
                    for s, w in awaiting.items()
                    for i, c in enumerate(w)
                    if abs(c) == 1
                ),
                None,
            )
            if unit is None:
                failures.append((cost, list(awaiting.values())))
                break
            s, i = unit
            z = awaiting.pop(s)
            if z[i] == -1:
                z = [-v for v in z]
            bank[s] = i, z
            for b, w in list(awaiting.items()):
                if w[i]:
                    v = w[i]
                    new = [u - v * t for u, t in zip(w, z, strict=True)]
                    if not any(new):
                        del awaiting[b]
                    else:
                        awaiting[b] = new
        stage.append([cost, len(bank)])
    return bank, stage, failures


def batches(m, fs, odd=True):
    n = 2 * m
    reps = []
    for s in masks(n, m):
        if odd:
            if min(rotate(t, n, r) for t in (s, reverse(s, n)) for r in range(n)) != s:
                continue
        elif not s & 1:
            continue
        reps.append(s)
    for t in range(2, n + 1, 2):
        yield t, [(s, [f.get(s, 0) for f in fs]) for s in reps if switches(s, n) == t]


def internal(a):
    # The reference vertex is n-1, always zero. Visit sites 0,1,...,n-2 in order.
    return a ^ (a << 1)


def degree_data(n, d):
    assert 2 <= d <= n
    x = (1 << n) - 1
    o = 1 << (n - 1)
    even = d - d % 2
    odd = d - (d % 2 == 0)
    cuts = []
    triples = []
    for a in range(1, o):
        t = (internal(a) & (o - 1)).bit_count()
        if t <= even:
            cuts.append(a)
        if odd < 3 or t > odd or a.bit_count() < 2:
            continue
        i = a & -a
        block = ((a + i) ^ a) & a
        if block == a:
            block = i
        triples.append((block, a ^ block, x ^ a))
    triples.sort(key=lambda z: (z[0] | z[1]).bit_count())
    assert n + 1 + len(cuts) + len(triples) == sum(comb(n, k) for k in range(d + 1))
    return cuts, triples


def price(p, n):
    return sum(switches(a, n) for a in p) // 2


def interpolate(vals, n, d):
    """Prefix samples of a polynomial in n bits to its table, using no division."""
    if d == 0:
        return [vals[0]] * (1 << n)
    if n <= d:
        return [vals[a] for a in range(1 << n)]
    b = 1 << (n - 1)
    w = {}
    delta = {}
    for a, v in vals.items():
        if a & b:
            continue
        if a | b in vals:
            delta[a] = vals[a | b] - v
        if not a & (b >> 1):
            w[a] = v
    for a, v in vals.items():
        if a & b and a & (b >> 1):
            w[a ^ b] = v
    u = interpolate(w, n - 1, d)
    g = interpolate(delta, n - 1, d - 1)
    return [
        u[a] + (j - int(bool(a & (b >> 1)))) * g[a] for j in (0, 1) for a in range(b)
    ]


def double_table(n, d, anchors, cuts, triples):
    """Decode 2f, allowing all input integers even if division by two would fail."""
    x = (1 << n) - 1
    o = 1 << (n - 1)
    g0 = anchors[0] + anchors[x]
    h0 = anchors[0] - anchors[x]
    g = {0: g0, **{a: g0 - c for a, c in cuts.items()}}
    h = {0: h0, **{a: 2 * anchors[a] - g[a] for a in bits(o - 1)}}
    for (a, b, c), t in triples.items():
        h[x ^ c] = h[a] + h[b] - h0 - t
    a = interpolate(g, n - 1, d - d % 2)
    if d == 2:
        b = [h[0] + sum(h[j] - h[0] for j in bits(z)) for z in range(o)]
    else:
        b = interpolate(h, n - 1, d - (d % 2 == 0))
    return [u + v for u, v in zip(a, b, strict=True)] + [
        u - v for u, v in zip(reversed(a), reversed(b), strict=True)
    ]


def truncated(f, d):
    n = len(f).bit_length() - 1
    x = (1 << n) - 1
    o = 1 << (n - 1)
    cuts, triples = degree_data(n, d)
    anchors = {a: f[a] for a in (0, x, *bits(o - 1))}
    C = {a: contrast(f, (a, x ^ a)) for a in cuts}
    V = {p: contrast(f, p) for p in triples}
    assert double_table(n, d, anchors, C, V) == [2 * z for z in f]
    r = max([switches(a, n) for a in cuts] + [price(w, n) for w in triples])
    assert r == (3 if n == d == 3 else min(n // 2 * 2, d + d % 2))
    t = sum(comb(n - 1, k) for k in range(2, d + 1))
    return [
        n,
        d,
        n + 1,
        len(cuts),
        len(triples),
        r,
        len(anchors) + len(C) + len(V) - t,
        t,
    ]


def sample(n, d):
    out = [
        (19 * (v**2) % 29) - v // 3 - 17 if v.bit_count() <= d else 0
        for v in range(1 << n)
    ]
    for i in range(n):
        for v in range(1 << n):
            if v >> i & 1:
                out[v] += out[v ^ (1 << i)]
    return out


def interpolation_cases():
    out = []
    for n in range(2, 11):
        for d in range(2, n + 1):
            out.append(truncated(sample(n, d), d))
    data = json.loads(release.SOURCE.read_bytes())
    assert hashlib.sha256(release.SOURCE.read_bytes()).hexdigest() == release.PIN
    for row in data.values():
        u = row["profiles"]
        f = [int(r[1] != u[0][1]) for r in u]
        check_table(f)
        z = release.moebius({i for i, v in enumerate(f) if v}, 6)
        d = max([2] + [a.bit_count() for a, c in enumerate(z) if c])
        truncated(f, d)
    return out


def label_word(m, r, j, c, kind, prime):
    h = 4 * r // m
    assert r % m == 0 and 1 <= j <= h
    a = (2 * r - 1) ** 2 + c + j - 1
    out = 0
    for i in range(2 * m):
        x = a + i * h
        if kind == "prime":
            bit = prime(x)
        else:
            assert kind.startswith("shortcut")
            for _ in range((h & -h).bit_length() - 1 + int(kind[8:])):
                x = x // 2 if x % 2 == 0 else (3 * x + 1) // 2
            bit = x & 1
        out |= bit << i
    return out


def prime_marks(limit):
    from math import isqrt, prod

    v = bytearray([1]) * (limit + 1)
    for i in range(2, isqrt(limit) + 1):
        if v[i]:
            v[i * i :: i] = bytes((limit - i * i) // i + 1)
    primes = [a for a in range(2, limit + 1) if v[a]]
    # Group trial divisors. Only the archived labels, all larger than the bound, are read.
    groups = [
        (primes[i], prod(primes[i : i + 256])) for i in range(0, len(primes), 256)
    ]

    @lru_cache(None)
    def mark(x):
        from math import gcd

        assert limit < x < limit * limit
        for p, q in groups:
            if p * p > x:
                break
            if gcd(x, q) > 1:
                return False
        return True

    return mark


def physical(m, block, fs):
    n = 2 * m
    check = prime_marks(
        1 + 2 * max(max(v[0] for v in b["radii"]) for b in block["bands"].values())
    )
    census = []
    for band, row in block["bands"].items():
        radii = {v[0] for v in row["radii"]}
        for key, data in row["labels"].items():
            c, kind = key.split("/")
            supply = {}
            used = set()
            for rep, records in data:
                assert rep not in supply
                supply[rep] = []
                for r, j, w in records:
                    assert r in radii and (r, j) not in used
                    used.add((r, j))
                    assert w == label_word(m, r, j, int(c), kind, check)
                    o = {rotate(w, n, u) for u in range(n)}
                    assert len(o) == n and min(o) == rep
                    supply[rep].append(o)
            fitted = row["table"][key]["attained"]
            for i in fitted:
                rebuilt = Counter()
                for s, records in supply.items():
                    a = fs[i].get(s, 0)
                    assert abs(a) <= len(records)
                    for w in records[: abs(a)]:
                        for z in w:
                            rebuilt[z] += 1 if a > 0 else -1
                assert dict(rebuilt) == fs[i]
            assert all(
                len(g) == max(abs(fs[i].get(s, 0)) for i in fitted)
                for s, g in supply.items()
            )
            census.append([band, key, len(used), len(fitted)])
    return {
        "bands": census,
        "distinct_prime_inputs": check.cache_info().currsize,
        "records": sum(e[2] for e in census),
        "tests": sum(e[3] for e in census),
    }


def board(m, older, newer):
    n = 2 * m
    x = (1 << n) - 1
    pivots, fs = columns(m)
    expected = next(v["pivots"] for v in older["radii"] if v["pairs"] == m)
    assert pivots == [sum(1 << j for j in v) for v in expected]
    P, A, errors = reduce_rows(batches(m, fs))
    assert not errors and len(P) == len(fs)
    V = [decoder(s, n) for s in P]
    assert all(price(p, n) == switches(s, n) for p, s in zip(V, P, strict=True))
    for p, s in zip(V, P, strict=True):
        assert len(p) == 2 + m % 2 and sum(p) == x
        for f in fs:
            assert hit(f, p) == central(f, p) == -2 * f.get(s, 0)
    for u in range(n):
        for sign in (-1, 1):
            p = release.loops([(u + sign * i) % n for i in range(n)])
            if len(p) <= m:
                assert all(not hit(f, p) for f in fs)
    mat = [[f.get(s, 0) for f in fs] for s in P]
    return {
        "pivots": pivots,
        "ranks": A,
        "selected_partitions": V,
        "columns": mat,
        "labels": physical(m, newer[str(n)], fs),
    }


def check_primitives():
    out = []
    for m in range(2, 7):
        n = m * 2
        x = (1 << n) - 1
        p, f = columns(m, False)
        assert len(p) == comb(n, m) // (m + 1)
        for i, s in enumerate(p):
            w = decoder(s, n)
            assert all(hit(g, w) == -2 * g.get(s, 0) for g in f)
            assert hit(f[i], w) == -2
        # The adjacent-pair column cannot be seen with fewer changes.
        g = polynomial([(i, i + 1) for i in range(0, n, 2)])
        assert primitive(g)
        assert min(switches(a, n) for a in g) == m + (m % 2)
        for z in (f[0], f[-1]):
            check_table([z.get(a, 0) for a in range(x + 1)])
            truncated([z.get(a, 0) for a in range(x + 1)], m)
        if m <= 3:
            for w in partitions(n):
                for g in f:
                    assert hit(g, w) == central(g, w)
        _, levels, err = reduce_rows(batches(m, f, False))
        assert not err
        out.append({"sites": n, "full_ranks": levels})
    return out


def run():
    old, now = map(archived, FILES)
    return {
        "archives": {**FILES, "campaign57/freezepath.json": release.PIN},
        "all": general(),
        "scope": "sites degree pins cuts triples changes Smith_1 Smith_2",
        "polynomial": interpolation_cases(),
        "primitive": check_primitives(),
        "physical": {str(2 * m): board(m, old, now) for m in (6, 7)},
    }

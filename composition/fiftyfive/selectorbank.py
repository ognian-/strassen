"""Prior-stable public selectors with one paid memory update."""

from collections import defaultdict
from functools import cache
from itertools import combinations
from math import comb

from ..fiftyfour._receivers import PAIRS, SINGLES, closure, dilate, flip
from ..fiftythree.receipts import frequencies
from ..liv_pilot.codes import MESSAGES
from .momentreads import JOINT, ORDER, family

EQUAL = sum(1 << j for j in range(512) if j >> 7 in (0, 3))
LAWS = ("uniform", "burst", "early")
SCALES = (55, 145, 1925)


def noise(P, kind):
    if not kind:
        return P
    ans = dilate(P)
    if kind == 2:
        ans |= flip(flip(P & EQUAL, 7), 8)
    return ans


def edits():
    yield ["none"], list(range(512))
    yield ["alias"], [(i & 255) | ((i & 128) << 1) for i in range(512)]
    for j in range(9):
        low = (1 << j) - 1
        for z in range(2):
            yield ["set", j, z], [(i & ~(1 << j)) | (z << j) for i in range(512)]
            yield (
                ["splice", j, z],
                [(i & low) | ((i >> (j + 1)) << j) | z << 8 for i in range(512)],
            )


def update(mask):
    return mask | (mask << 1 & 511) | ((mask & 256) >> 1)


def response(mask, L):
    old = {}
    for how, items in edits():
        truth = sum((L >> t & 1) << i for i, t in enumerate(items))
        old[tuple(how)] = truth
        if how[0] != "none":
            assert all(
                (L >> items[i] & 1) == (L >> items[i & update(mask)] & 1)
                for i in range(512)
            )

    def part(parts):
        groups = defaultdict(list)
        for i in range(512):
            groups[tuple(v >> i & 1 for u, v in old.items() if u[0] in parts)].append(i)
        return groups

    output = []
    for how in (
        ("none",),
        ("none", "set"),
        ("none", "set", "alias"),
        ("none", "set", "alias", "splice"),
    ):
        cells = part(how)
        support = sum(
            1 << i
            for i in range(9)
            if any(flip(v, i) != v for u, v in old.items() if u[0] in how)
        )
        output.append([len(cells), support])
    return output


def census(s, kind):
    rows = frequencies(s)
    bad = {
        q: sum(1 << v for v, d, _ in rows if d and not q & d)
        for q in (0, *SINGLES, *PAIRS)
    }
    actual = sum(1 << v for v, _, _ in rows)
    # Weight comparison on the original histories checks complement symmetry.
    w, priors, books = family(s)
    assert len(w) == 20
    counts = {v: [[0, 0, 0] for _ in LAWS] for v, _, _ in rows}
    for l, m in enumerate(MESSAGES):
        for i, j in combinations(range(11), 2):
            v = int(
                "".join(str(m >> int(s[k]) & 1) for k in range(11) if k not in (i, j))[
                    ::-1
                ],
                2,
            )
            for x, c in enumerate((1, 1 + 9 * (j == i + 1), (11 - i) * (11 - j))):
                for h, p in enumerate(priors):
                    counts[v][x][h] += c * p[l]
    for v, _, c in rows:
        for i, law in enumerate(LAWS):
            assert counts[v][i][0] == 2 * c[law]
            for a in range(3):
                assert counts[v][i][a] + counts[511 - v][i][a] == 4 * c[law]

    @cache
    def sums(P):
        return tuple(sum(c[t] for v, _, c in rows if P >> v & 1) for t in LAWS)

    selected = {}
    seen = set()
    for a in (0, *SINGLES):
        for K, L in enumerate(closure(noise(bad[a], kind))):
            H = noise(L, kind) & actual
            b = next((x for x in (*SINGLES, *PAIRS) if not H & bad[x]), None)
            if b is None:
                continue
            assert not bad[a] & ~H and not any(
                (L >> v ^ L >> (511 - v)) & 1 for v in range(256)
            )
            l = a.bit_count()
            u = b.bit_count()
            seen.add(H)
            # Direct connector is charged separately. Compare projected
            # installations at equal support, update width and tariff.
            for x, (m, d) in enumerate(zip(sums(H), SCALES, strict=True)):
                val = l * 20 * d + (u - l) * m
                key = (x, K.bit_count(), update(K).bit_count())
                rec = (val, K, a, b)
                if key not in selected or rec < selected[key]:
                    selected[key] = rec
    return rows, bad, priors, books, selected, len(seen)


def envelope(lines):
    out = []
    for a, b, name in lines:
        lo = 1
        hi = None
        for x, y, _ in lines:
            if b == y:
                if x < a:
                    hi = 0
                    break
            elif y > b:
                lo = max(lo, -((x - a) // (y - b)))
            else:
                h = (x - a) // (b - y)
                hi = h if hi is None else min(hi, h)
        if hi is None or lo <= hi:
            out.append((lo, hi, a, b, name))
    return sorted(out, key=lambda r: (r[0], r[2], r[3], str(r[4])))


def first(lines, ref):
    # First strict improvement on a fixed baseline for each technology.
    best = {}
    x, y, _ = ref
    for a, b, name in lines:
        if b >= y:
            continue
        lo = max(1, (a - x) // (y - b) + 1)
        if name[0] not in best or lo < best[name[0]]:
            best[name[0]] = lo
    return best


def menu(n, sign, denom, fee, err, avail, priors, books):
    d = SCALES[n]

    # All charges have denominator 40*d*fee. The sender's central book is installed.
    def prefix(book):
        return (
            sum((1 + (a != "0")) * p for a, p in zip(book, priors[sign], strict=True))
            * d
            * fee
            + 40 * d
        )

    ref = (0, prefix(books[0]), ["keep"])
    lines = [ref]
    if sign:
        t = sum(x != y for x, y in zip(books[0], books[sign], strict=True))
        patch = 5 + (comb(20, t) - 1).bit_length() + t
        lines.append(((1 + 40) * denom, prefix(books[sign]), ["book", 40]))
        lines.append(((1 + patch) * denom, prefix(books[sign]), ["patch", patch]))
    for (x, k, r), (v, K, a, b) in avail.items():
        if x != n or not k:
            continue
        static = r + (1 << (k - 1)) + 9 * (k != 9)
        effort = 3 * r + 2 if err == "transient" else r
        lines.append(
            (
                static * denom,
                2 * v * fee + 40 * d * (effort + 1),
                ["sensor", K, a, b, r],
            )
        )
    return lines


def failures(rows, L, a, b):
    # Old and updated truth must be physical. Report a legal failure
    # of the specific observer, then one forced by the two books.
    E = {v: d for v, d, _ in rows}
    result = {}
    for how, items in edits():
        kind = how[0]
        if kind == "none":
            continue
        obj = result.setdefault(kind, [None, None])
        for h in range(2):
            if obj[h] is not None:
                continue
            seen = defaultdict(dict)
            for x in sorted(E):
                z = items[x]
                if z not in E:
                    continue
                y = L >> z & 1
                if h and (not E[z] or E[z] & (a if y else b)):
                    continue
                cur = seen[L >> x & 1]
                if 1 - y in cur:
                    w = cur[1 - y]
                    obj[h] = [how, w, x, items[w], z]
                    break
                cur[y] = x
    return result


def proof(rows, bad, kind, K, a, b):
    L = closure(noise(bad[a], kind))[K]
    H = noise(L, kind)
    assert not H & bad[b]
    # Replay every physical target after every possible old single fault.
    visits = 0
    legal = {v: d for v, d, _ in rows}
    for _, items in edits():
        for i, y in enumerate(items):
            if y not in legal:
                continue
            for j in range(-1, 9) if kind == 2 else (-1,):
                x = i if j < 0 else i ^ 1 << j
                z = items[x & update(K)]
                assert L >> z & 1 == L >> items[x] & 1
                q = b if L >> z & 1 else a
                assert not legal[y] or q & legal[y]
                visits += 1
    return [K, a, b, visits, response(K, L), failures(rows, L, a, b)]


def study(s):
    out = {}
    reliable = census(s, 0)
    naive = census(s, 1)
    robust = census(s, 2)
    rows, bad, p, B, avail, _ = reliable
    # A full trusted table reads a corrected receipt and always pays one access.
    # A raw table sharing the noisy connector has no such privilege.
    leaks = []
    for (n, k, r), (v, K, a, b) in naive[4].items():
        U = closure(noise(bad[a], 1))[K]
        if unsafe := noise(U, 2) & bad[b] | noise((1 << 512) - 1 - U, 2) & bad[a]:
            y = (unsafe & -unsafe).bit_length() - 1
            leaks.append([n, k, r, K, a, b, y, y ^ 384])
    out["marginal"] = [len(naive[4]), len(leaks), leaks[:2]]
    for err in ("reliable", "transient", "persistent"):
        current = robust if err == "persistent" else reliable
        picked = set()
        records = []
        for n in range(3):
            direct = min(v for (x, k, r), (v, *_) in avail.items() if x == n and k == 9)
            assert direct == min(v for (x, *_), (v, *_) in avail.items() if x == n)
            for fee in (32, 64):
                denom = 40 * SCALES[n] * fee
                table = (521 * denom, 2 * direct * fee + 40 * SCALES[n], ["table"])
                for sign in range(3):
                    lines = menu(n, sign, denom, fee, err, current[4], p, B)
                    ref = lines[0]
                    comp = lines + [table]
                    for connected in (False, True):
                        opts = lines if connected else comp
                        hull = envelope(opts)
                        for _, _, x, y, _ in hull:
                            assert x % denom == 0
                        picked.update(
                            tuple(name[1:4]) for *_, name in hull if name[0] == "sensor"
                        )
                        records.append(
                            [
                                n,
                                fee,
                                sign,
                                int(connected),
                                denom,
                                first(opts, ref),
                                [[u, v, x // denom, y, t] for u, v, x, y, t in hull],
                            ]
                        )
        # Also keep the smallest-work max-cap selectors, even if dominated.
        for n in range(3):
            _v, K, a, b = min(x for (l, _, _), x in current[4].items() if l == n)
            picked.add((K, a, b))
        out[err] = [
            current[5],
            records,
            [proof(rows, bad, 2 * (err == "persistent"), *q) for q in sorted(picked)],
        ]
    return out


def run(times, inputs):
    return {s: study(s) for s in (JOINT, ORDER)}

"""Exact hidden-seam costs, request inclusion and degree on nested physical rings."""

from functools import cache

from ..fiftynine.ringshift import branches, family, mask, rise, solve, strip


def reduced(seq):
    out = []
    for x in sorted(set(seq), key=int.bit_count):
        if not any(x & y == y for y in out):
            out.append(x)
    return tuple(sorted(out))


@cache
def terms(n, p):
    sites = [
        (j, k, *t)
        for j, d in enumerate(zip(strip((0,) * n), strip((4,) * n), strict=True))
        for k, t in enumerate(d)
        if k == 0 or j % 5 < 4
    ]
    full = family([(x, y) for _, _, x, y in sites], p)
    events = []
    for m in full:
        lower = [0] * n
        upper = [4] * n
        need = 0
        for z in rise(m):
            j, t, _, _ = sites[z]
            need |= 1 << j
            r, i = divmod(j, 5)
            if t:
                lower[r] = max(lower[r], i + 1)
            else:
                upper[r] = min(upper[r], i)
        events.append((need, tuple(lower), tuple(upper)))
    each = reduced(
        s for s, l, h in events if all(a <= b for a, b in zip(l, h, strict=True))
    )
    joint = reduced(s for s, l, h in events)
    return each, joint, events


def maxima(F, V):
    omit = (0,)
    for f in sorted(F, key=int.bit_count):
        omit = reduced(
            u for m in omit for u in ([m] if m & f else [m | 1 << j for j in rise(f)])
        )
    return sorted(V ^ m for m in omit)


@cache
def counts(F):
    if 0 in F:
        return 0, 0
    if not F:
        return 1, 1
    V = mask(F)
    j = max(rise(V), key=lambda j: sum(u >> j & 1 for u in F))
    total = 0
    alt = 0
    for bit, G in enumerate(branches(F, j)):
        size, sign = counts(G)
        free = (V ^ mask(G)).bit_count() - 1
        total += size << free
        if not free:
            alt += (-1) ** bit * sign
    return total, alt


def expanded(n):
    return [
        t
        for j, d in enumerate(zip(strip((0,) * n), strip((4,) * n), strict=True))
        for k, t in enumerate(d)
        if k == 0 or j % 5 < 4
    ]


def certificate(n):
    V = expanded(n)
    assert len({x for x, _ in V}) == len(V)

    def v(x):
        return 0 if x % 5 else 1 + v(x // 5)

    bound = max(
        sum(v(x - X) for j, (X, _) in enumerate(V) if i != j)
        for i, (x, _) in enumerate(V)
    )
    assert terms(n, bound + 1)[:2] == terms(n, 5)[:2]
    return bound


def joint(n, S, p):
    points = [strip((a,) * n) for a in (0, 4)]

    def val(m):
        d = solve(tuple(sorted({V[j] for V in points for j in rise(m)})), p)
        assert d >= 0
        return d

    return max([val(m), m] for m in S)


def native(name, lines):
    import subprocess
    from pathlib import Path
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as root:
        src = Path(__file__).with_name(f"north_{name}.cpp")
        out = Path(root) / name
        subprocess.run(
            ["c++", "-O2", "-std=c++17", str(src), "-o", str(out)], check=True
        )
        s = subprocess.run(
            [str(out)],
            input="".join(" ".join(map(str, row)) + "\n" for row in lines),
            capture_output=True,
            check=True,
            text=True,
        ).stdout
    return [list(map(int, r.split())) for r in s.splitlines()]


def census(n, p, F):
    V = mask(F)
    q, a = counts(F)
    K = maxima(F, (1 << (5 * n)) - 1)
    return {
        "masks": F,
        "used": V,
        "accepted": q << (5 * n - V.bit_count()),
        "alternating": a,
        "maximal": len(K),
    }, K


def run():
    data = []
    fees = []
    degree = []
    for n in range(1, 5):
        row = {"n": n, "bound": certificate(n), "series": []}
        data.append(row)
        for p in (1, 2, 3, 4, 5):
            if p < 4:
                assert terms(n, p)[:2] == terms(n, 1)[:2]
            E, J, _ = terms(n, p)
            x, S = census(n, p, E)
            y, T = census(n, p, J)
            assert all(any(v & u == v for v in J) for u in E)
            fees.extend([[len(F), *F] for F in (E, J)])
            degree.append([n, p, len(S), *S])
            y["degree"] = joint(n, T, p)
            row["series"].append({"p": p, "each": x, "joint": y})
    bills = iter(native("price", fees))
    ds = iter(native("degree", degree))
    for row in data:
        n = row["n"]
        for pair in row["series"]:
            p = pair["p"]
            for name in ("each", "joint"):
                price, depth, roots, _ = next(bills)
                branch = pair[name]
                if branch["alternating"]:
                    assert depth == branch["used"].bit_count()
                branch.update(price=price, depth=depth, roots=roots)
            d, k, m = next(ds)
            cuts = [k // (5**i) % 5 for i in range(n)]
            nodes = strip(cuts)
            assert solve(tuple(nodes[j] for j in rise(m)), p) == d
            pair["each"]["degree"] = [d, m, cuts]
    assert not list(bills) and not list(ds)
    return data

"""Independent rank census across all relative projectivities on two pairs."""

from collections import Counter
from itertools import product
from math import comb
from subprocess import check_output

from ._prioritysets import build


def unit(a, p):
    z = pow(next(x % p for x in a if x % p), -1, p)
    return tuple((x * z) % p for x in a)


def pgl(p):
    for a, b, c, d in product(range(p), repeat=4):
        if (a * d - b * c) % p and next(x for x in [a, b, c, d] if x) == 1:
            yield a, b, c, d


def mul(x, y, p):
    a, b, c, d = x
    l, m, r, s = y
    return unit((a * l + b * r, a * m + b * s, c * l + d * r, c * m + d * s), p)


def action(x, p):
    a, b, c, d = x

    def div(g, h):
        return g * pow(h, -1, p) % p if h % p else p

    return tuple(div(a * k + b, c * k + d) for k in range(p)) + (div(a, c),)


def conjugacy(p):
    group = set(pgl(p))
    assert len(group) == p * (p * p - 1)
    first = [*((x, 0, 0, 1) for x in range(1, p)), (1, 1, 0, 1)]
    todo = set(group)
    for R in [*first, *sorted(group)]:
        u = unit(R, p)
        if u not in todo:
            continue
        orbit = {
            mul(mul(g, u, p), (d, -b, -c, a), p) for g in group for a, b, c, d in [g]
        }
        assert orbit <= todo
        todo -= orbit
        yield R, len(orbit)
    assert not todo


def cycle_type(R, p):
    image = action(R, p)
    unseen = set(image)
    parts = []
    while unseen:
        x = min(unseen)
        l = 0
        while x in unseen:
            unseen.remove(x)
            x = image[x]
            l += 1
        parts.append(l)
    return sorted(parts)


def mixed(t, p):
    return any(0 < x < p for x in t)


def tag(a, p):
    f = a.count(p + 1)
    return f, any(x in (0, p) for x in a)


def table(exe, p, field=None):
    group = list(conjugacy(p)) if field is None else list(field.conjugacy())
    read = f"{p} {len(group)}\n" + "".join(
        " ".join(map(str, R)) + "\n" for R, _ in group
    )
    if field is not None:
        read = read.replace("\n", "\n" + field.data(), 1)
    raw = check_output([exe], input=read.encode()).splitlines()
    end, left, accepted = map(int, raw.pop().split())
    assert end == -1 and accepted == len(raw) == len(set(raw))
    out = [
        {
            "relative": R,
            "conjugates": k,
            "cycles": cycle_type(R, p) if field is None else field.cycles(R),
            "histogram": Counter(),
            "coupled": [],
        }
        for R, k in group
    ]
    for line in raw:
        k, x, y = line.decode().split()
        A, C = [tuple(int(c, 16) for c in z) for z in (x, y)]
        r = out[int(k)]
        assert mixed(A, p) == mixed(C, p)
        orbit = p - 1 if mixed(A, p) else 1
        if not mixed(A, p):
            name = "coordinate"
        elif not int(k):
            # Two complementary directions (plus full or empty slots).
            assert len({i for i in A if i <= p}) == 2
            name = "basis"
        else:
            assert tag(A, p) == tag(C, p)
            f, b = tag(A, p)
            name = f"{'axis' if b else 'mixed'}{f}"
            r["coupled"].append(x + " " + y)
        r["histogram"][name] += orbit
    n = comb(p + 1, 3)
    for i, r in enumerate(out):
        assert r["histogram"]["coordinate"] == n * n
        r["total"] = sum(r["histogram"].values())
        r["histogram"] = dict(sorted(r["histogram"].items()))
        if not i:
            assert r["total"] == n + n * (n - 1) * comb(p + 1, 2)
    return {
        "field": p,
        "left_representatives": left,
        "pair_representatives": accepted,
        "classes": out,
        "all_relative": sum(r["total"] * r["conjugates"] for r in out),
        "coupled": sum(len(r["coupled"]) * (p - 1) * r["conjugates"] for r in out),
    }


def run(times, inputs):
    with build("framepairs") as exe:
        return [table(exe, p) for p in (2, 3, 5, 7)]

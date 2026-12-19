"""Generate coincident failure masks at multiple arithmetic scales."""

from pathlib import Path
from string import ascii_lowercase
from tempfile import TemporaryDirectory

from ..eighteen import variations as old
from ..eighteen.profiles import j, rows, vector
from ..nine.matrix import build

PRIVATE = 16383 ^ (8 | 32 | 256)


def small(f, size):
    def on(i):
        return (f >> (i - 1)) & 1

    a = 1 + on(6) * (1 + 3 * on(7))
    ell = 4 if a == 2 else 1 + on(10) if a == 1 else 9701
    m = (7 if a == 2 else 1 if a == 1 else 47525) + (2**size if on(9) else 0)
    b = int(a == 1)
    p = m + ell * (3 - a) - b * (6 * a - 10)
    t = 2**size
    z = p * m + p * ell * (p - a) + t * (p * p - 2 * a * p + 1)
    y = (z - 1) // (p + 1 - a)
    q = 1 + (p + 1 - a) * y
    assert z >= q and 2 * q >= z and y >= ell + 2
    e = 0 if on(4) else 4 + p + q + z
    u = 1 if not on(7) else 2 if a == 5 else 0
    d = dict(
        a=a,
        b=b + on(12),
        c=on(11),
        d=0,
        e=e,
        f=17 + on(3),
        g=on(2),
        h=z - q,
        i=((ell - 1) // (a - 1) + on(10)) if a > 1 else 0,
        j=2 * q - z,
        k=0,
        l=ell,
        m=m,
        n=2,
        o=1 - on(5),
        p=p,
        q=q,
        r=0,
        s=on(13),
        t=t + on(14),
        u=u,
        v=y - ell - 2 + on(8),
        w=on(1),
        x=1,
        y=y,
        z=z,
    )
    if on(11) and u == 0:
        d.update(u=2)
    return tuple(d[k] for k in ascii_lowercase)


def large(f, w):
    def on(i):
        return (f >> (i - 1)) & 1

    e = 32 + 9 * w
    o, Y = 1, 0
    for _ in range(e):
        o, Y = (e + 1) * o + e * (e + 2) * Y, o + (e + 1) * Y
    assert Y % e == 0
    a = Y // e - 1
    d = dict(
        a=a,
        b=on(9) + on(12),
        c=0,
        d=0,
        e=e,
        f=17 + on(3),
        g=on(2),
        h=2,
        i=on(10),
        j=5,
        k=0,
        l=1,
        m=a + (6 * a - 10) * on(9),
        n=2,
        o=o,
        p=3,
        q=16 + 9 * w,
        r=on(7),
        s=1 + on(13),
        t=3 * on(9) + on(14),
        u=1,
        v=2 * a - 3 + on(8),
        w=1 + w + on(1),
        x=2 * a * a - 1 + 9 * w if on(11) else 1,
        y=2 * a,
        z=9,
    )
    return tuple(d[k] for k in ascii_lowercase)


def trials():
    for f, q in rows().items():
        yield f, q
        if f & 24 and (f & 296).bit_count() >= 2:
            for n in (12, 150):
                yield f, small(f, n)
        if not f & 24 and f & 32 and f & 256:
            yield f, large(f, 5)


def projected(batch, cal):
    g, roots, _ = j.p.graph()
    flags, work, width = j.t.compile_batch(g, roots, [q for f, q in batch])
    if j.failures(flags, len(batch)) != [f for f, q in batch] or any(min(q) < 0 for f, q in batch):
        raise ArithmeticError("failure set")
    cost, _ = j.e.charge(g, [dict(zip(ascii_lowercase, q)) for f, q in batch], cal)
    return j.grouped(work), width, cost


def run(times, inputs):
    # Reuse the certified private directions of XVIII on the original family.
    masks = {f: f & PRIVATE for f in range(16384) if f & 1048}
    private = sum(min(v.bit_count(), f.bit_count() - 1) for f, v in masks.items())
    cal = j.calibration()
    table = {}
    total = list(trials())
    for i in range(0, len(total), 128):
        batch = total[i : i + 128]
        groups, _, cost = projected(batch, cal)
        for k, ((f, q), z) in enumerate(zip(batch, cost, strict=True)):
            v = vector(f, {u: sum(z[j] for j in ids) for u, ids in groups.items()})
            table[i + k] = old.quotient(v, masks)
    with TemporaryDirectory() as d:
        rank, width = old.elimination(build(d, "rank", Path(old.__file__).parent), table)
    return dict(
        trials=len(total),
        columns=width,
        private=private,
        rank=rank,
        lower=rank + private,
        beyond=beyond(cal),
    )


def boundary():
    for mask in range(64):
        h, v, o, m, ell, t = [mask >> i & 1 for i in range(6)]
        d = dict(a=1, c=0, e=0, h=h, l=1 + ell, m=1 + m, o=1, t=t, u=o, v=2 - ell + v, x=1, y=3)
        q = tuple(d.get(k, 0) for k in ascii_lowercase)
        yield sum(1 << i for i, x in enumerate(j.p.constraints(q)) if x), q


def beyond(cal):
    masks = [f for f in range(16384) if not f & 1048 and f & 4128 == 4128]
    panel = []
    for f in masks:
        panel.extend((f, large(f, w)) for w in (0, 5))
    g, roots, _ = j.p.graph()
    _, work, _ = j.t.compile_batch(g, roots, [panel[0][1]])
    letters = {}
    for i, (op, name, *_) in enumerate(g.nodes):
        if op == "load" and isinstance(name, str):
            u = sum(1 << j for j, v in enumerate(work) if v >> i & 1)
            if u.bit_count() == 1:
                letters.setdefault(u, name)
    for f in masks:
        q = large(f, 0)
        for u, v in letters.items():
            if u & f:
                z = list(q)
                z[ascii_lowercase.index(v)] += 2**2048
                panel.append((f, tuple(z)))
    size = len(panel)
    more = list(boundary())
    if len({f for f, q in more}) != 64 or any(f & (1048 | 32) for f, q in more):
        raise ArithmeticError("boundary")
    panel.extend(more)
    answer = dict(masks=len(masks), boundary=sorted(f for f, q in more), profiles=len(panel))
    tables = [{}, {}]
    for i in range(0, len(panel), 128):
        b = panel[i : i + 128]
        groups, x, y = projected(b, cal)
        for tab, charges in zip(tables, (x, y)):
            for k, ((f, q), z) in enumerate(zip(b, charges, strict=True)):
                vec = vector(f, {u: sum(z[j] for j in ids) for u, ids in groups.items()})
                tab[i + k] = {a: b for a, b in vec.items() if not (a // 16) & 1048}
    with TemporaryDirectory() as d:
        exe = build(d, "rank", Path(old.__file__).parent)
        for key, tab in zip(("width", "calibrated"), tables):
            first = old.elimination(exe, {k: v for k, v in tab.items() if k < size})
            allrows = old.elimination(exe, tab)
            answer[key] = dict(first=first, combined=allrows, lower=89088 + allrows[0])
    return answer

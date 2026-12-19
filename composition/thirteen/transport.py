"""Close additional overlaps on the twelve product-section cycles."""

import json
from itertools import product
from random import Random
from time import perf_counter
from ..campaign12 import ARCHIVE
from ..twelve.transport import t, dot, data, assignment, tree_frames, trees, TEN


def verify(spaces, edges, reading, section, frames):
    for w, x, f in zip(spaces, section, frames, strict=True):
        if (
            len(f) != len(w)
            or len(t.basis(f)) != len(w)
            or len(t.basis(f + w)) != len(w)
            or dot(reading, f) != 1
            or f[0] != x
        ):
            raise ArithmeticError("frame")
    for (i, j), h in edges.items():
        f = t.mapper(frames[i], frames[j])
        if any(f(v) != v for v in h):
            raise ArithmeticError("overlap")


def glue(spaces, edges, reading, section, seed):
    # Quotient the direct sum by all common identifications, including
    # the proposed section. Each fibre must still inject.
    d = len(spaces[0])
    inc = [t.mapper(w, [1 << (i * d + j) for j in range(d)]) for i, w in enumerate(spaces)]
    links = [inc[i](v) ^ inc[j](v) for (i, j), h in edges.items() for v in h]
    u = inc[0](section[0])
    links.extend(u ^ f(v) for f, v in zip(inc, section))
    pivot = {v.bit_length(): v for v in t.basis(links)}

    def reduce(v):
        out = 0
        while v:
            h = v.bit_length()
            if h in pivot:
                v ^= pivot[h]
            else:
                bit = 1 << (h - 1)
                out |= bit
                v ^= bit
        return out

    cols = [[reduce(f(v)) for v in w] for w, f in zip(spaces, inc)]
    if any(len(t.basis(c)) != d for c in cols):
        return False
    # Choose a common d-coordinate projection with prescribed reading.
    # A search failure is inconclusive. Every success is checked directly.
    rng = Random(seed)
    q = reduce(u)
    for _ in range(6):
        rows = [[dot(reading, w)] for w in spaces]
        for j in range(1, d):
            for _ in range(1024):
                v = rng.getrandbits(len(spaces) * d)
                if (q & v).bit_count() % 2:
                    v ^= q & -q
                add = []
                for prev, c in zip(rows, cols):
                    r = dot(v, c)
                    if len(t.basis(prev + [r])) <= j:
                        break
                    add.append(r)
                else:
                    for prev, r in zip(rows, add):
                        prev.append(r)
                    break
            else:
                break
        else:
            frames = []
            for w, labels in zip(spaces, rows):
                inv = t.mapper([dot(1 << j, labels) for j in range(d)], w)
                frames.append([inv(1 << j) for j in range(d)])
            verify(spaces, edges, reading, section, frames)
            return frames
    return None


def triangle():
    def p(i, j, k):
        return t.atom_mask(t.SHAPE, (1 << i, 1 << j, 1 << k))

    a = [p(i, i, i) for i in range(3)]
    u = a[0] ^ a[1] ^ a[2]
    z = p(3, 0, 3) ^ p(0, 3, 3)
    e = [z, z ^ u ^ a[1], z ^ u ^ a[0]]
    spaces = [[u, e[i - 1], e[i]] for i in range(3)]
    edges = {(0, 1): [u, e[0]], (1, 2): [u, e[1]], (0, 2): [u, e[2]]}
    points = {t.atom_mask(t.SHAPE, p) for p in product(range(1, 16), repeat=3)}
    for i, w in enumerate(spaces):
        if {v for v in points if len(t.basis(w + [v])) == 3} != {a[i]}:
            raise ArithmeticError("products")
    if any(len(t.basis(spaces[i] + spaces[j])) != 4 for i, j in edges):
        raise ArithmeticError("intersection")
    paths = []
    for edge in edges:
        subset = {k: v for k, v in edges.items() if k != edge}
        frames = tree_frames(spaces, edges, list(subset), a, u)
        verify(spaces, subset, u, a, frames)
        paths.append(frames)
    if not assignment([[v] for v in a], edges):
        raise ArithmeticError("local")
    # Edge identifications plus a common first vector force e0=e1=e2.
    if glue(spaces, edges, u, a, 0) is not False:
        raise ArithmeticError("collapse")
    alt = glue(spaces, edges, u, [u] * 3, 1)
    if not alt:
        raise ArithmeticError("flat control")
    return dict(section=a, reading=u, spaces=spaces, edges=e, trees=paths, flat=alt)


def sections(opts, edges):
    # All choices outside the total incident span are equivalent via
    # a reading-preserving basis change fixing that span pointwise.
    reduced = []
    for i, group in enumerate(opts):
        basis = t.basis(v for e, h in edges.items() if i in e for v in h)
        inside = [v for v in group if len(t.basis(basis + [v])) == len(basis)]
        outside = [v for v in group if v not in inside]
        reduced.append(inside + outside[:1])
    common = {e: set(reduced[e[0]]) & set(reduced[e[1]]) for e in edges}

    def visit(domains):
        if all(len(g) == 1 for g in domains):
            yield [g[0] for g in domains]
            return
        i = min((i for i, g in enumerate(domains) if len(g) > 1), key=lambda j: len(domains[j]))
        for x in domains[i]:
            sub = domains.copy()
            sub[i] = [x]
            yield from propagate(sub, [i])

    def propagate(ds, active):
        while active:
            i = active.pop()
            for e, h in common.items():
                if i not in e:
                    continue
                j = sum(e) - i
                keep = [
                    y for y in ds[j] if any(y == x or (x not in h and y not in h) for x in ds[i])
                ]
                if not keep:
                    return
                if len(keep) < len(ds[j]):
                    ds[j] = keep
                    active.append(j)
        yield from visit(ds)

    yield from propagate(reduced, list(range(len(opts))))


def extensions(vertices, spaces, overlap, options, b, cycle):
    n = len(vertices)
    w = [spaces[i] for i in vertices]
    opts = [options[i] for i in vertices]
    h = {
        (vertices.index(i), vertices.index(j)): v
        for (i, j), v in overlap.items()
        if i in vertices and j in vertices
    }
    original = sum(1 << list(h).index(tuple(map(vertices.index, e))) for e in cycle)
    # Downward propagation from maximal local and flat graphs.
    size = 1 << len(h)
    connected = bytearray(size)
    for m in trees(list(h), n):
        connected[m] = 1
    for m in range(1, size):
        if not connected[m]:
            connected[m] = any(connected[m ^ (1 << j)] for j in range(len(h)) if m >> j & 1)
    feasible = bytearray(size)
    flat = bytearray(size)
    certificates = []
    collapsed = []
    for m in range(size - 1, 0, -1):
        if not connected[m] or flat[m] or m & original == original:
            continue
        edges = {k: v for j, (k, v) in enumerate(h.items()) if m >> j & 1}
        section = assignment(opts, edges)
        if not section:
            continue
        if m.bit_count() == n - 1:
            frames = tree_frames(w, h, list(edges), section, b)
        else:
            frames = glue(w, edges, b, section, m)
        if not frames:
            failed = unknown = 0
            for alt in sections(opts, edges):
                frames = glue(w, edges, b, alt, m)
                if frames:
                    section = alt
                    break
                failed += 1
                unknown += frames is None
            if not frames:
                if not failed:
                    raise ArithmeticError("local missing")
                collapsed.append([m, failed, unknown])
        sub = m
        while sub:
            feasible[sub] = connected[sub]
            if frames:
                flat[sub] = connected[sub]
            sub = (sub - 1) & m
        if frames:
            verify(w, edges, b, section, frames)
            certificates.append(dict(mask=m, section=section, frames=frames))
    if assignment(opts, [e for j, e in enumerate(h) if original >> j & 1]):
        raise ArithmeticError("original cycle")
    counts = []
    for k in range(n - 1, len(h) + 1):
        counts.append(
            [
                k,
                *[
                    sum(v for m, v in enumerate(row) if m.bit_count() == k)
                    for row in (connected, feasible, flat)
                ],
            ]
        )
    if any(v[2] for v in collapsed) or len(collapsed) != sum(feasible) - sum(flat):
        raise ArithmeticError("unclosed projections")
    return dict(
        vertices=vertices,
        edges=list(h),
        original=original,
        counts=counts,
        certificates=certificates,
        collapsed=collapsed,
        nonflat=[m for m in range(size) if feasible[m] and not flat[m]],
    )


def run(times, inputs):
    panel = json.loads((ARCHIVE / "transport.json").read_text())
    old = json.loads((TEN / "transport.json").read_text())
    result = {}
    for k, r in panel.items():
        cycles = [c for c in r.get("cores", []) if c["cycle"]]
        if k == "triangle" or not cycles:
            continue
        start = perf_counter()
        _, spaces, h = data(old[k])
        result[k] = [
            extensions(c["vertices"], spaces, h, r["options"], old[k]["reading"], c["edges"])
            for c in cycles
        ]
        times[k] = perf_counter() - start
    return dict(triangle=triangle(), cycles=result)

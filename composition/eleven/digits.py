"""Rebuild legal routes, compare markings and retain the actual binary subspaces."""

import json
from collections import Counter
from functools import lru_cache
from itertools import combinations
from time import perf_counter

from ..campaign10 import ARCHIVE
from ..geometry import basis
from ..rdic_fox_pilot import observations, select
from ..route_words import commutator, magnus
from ..ten import digits as x

BASES = x.BASES
CENTRES = (294001, 1524181, 3085553)


@lru_cache(None)
def carry(n, a, z):
    return x.route(n, a, z)


def components(faces, routes):
    # A surviving route can become isolated when its partner is removed.
    labels = {a: a for a in routes}
    for a, b in faces:
        if a in routes and b in routes:
            i, j = sorted((labels[a], labels[b]))
            for v in labels:
                if labels[v] == j:
                    labels[v] = i
    return sorted(set(labels.values()))


def columns(n, z, representatives):
    if not representatives:
        return []
    ref = carry(n, representatives[0], z)
    return [tuple(i - j for i, j in zip(carry(n, a, z), ref)) for a in representatives[1:]]


def summary(vectors):
    matrix = [r for r in zip(*vectors) if any(r)]
    d = x.smith(matrix)
    return [len(vectors), len(d), [v for v in d if v > 1]]


def profile(n, graph, rule):
    edges = squares = 0
    vectors = []
    for z, faces in graph.items():
        keep = [e for e, bases in faces.items() if any(rule(n, e, b) for b in bases)]
        routes = {a for e in keep for a in e}
        squares += len(keep)
        edges += len(routes)
        vectors.extend(columns(n, z, components(keep, routes)))
    return [edges, squares, *summary(vectors)]


def deletions(n, graph, original):
    base = {}
    counts = Counter()
    examples = {}
    for z, faces in graph.items():
        routes = {a for e in faces for a in e}
        base[z] = columns(n, z, components(faces, routes))
        for a, b in faces:
            if carry(n, a, z) != carry(n, b, z):
                raise ArithmeticError("face")
    all_cols = sum(base.values(), [])
    if summary(all_cols) != original:
        raise ArithmeticError("original")
    # Cache identical changes. Most deletions only replace a representative.
    cache = {}
    for z, faces in graph.items():
        routes = {a for e in faces for a in e}
        for v in sorted(routes):
            new = columns(n, z, components(faces, routes - {v}))
            key = (tuple(base[z]), tuple(new))
            if key not in cache:
                cache[key] = (
                    original
                    if new == base[z]
                    else summary(new + sum((vs for h, vs in base.items() if z != h), []))
                )
            tag = json.dumps(cache[key])
            counts[tag] += 1
            examples.setdefault(tag, (n, v, z))
    return [dict(result=json.loads(k), count=v, example=examples[k]) for k, v in counts.items()]


def increment(n, e, b, max_digit):
    for x0 in e:
        d = abs(x0 - n)
        if not d:
            return False
        while d % b == 0:
            d //= b
        if d > max_digit:
            return False
    return True


def marking(record, name, order, rotations):
    # The marks are chosen directly on integer endpoints. If a digit
    # letter has nonzero carry, the universal target kills its image.
    loops = record["loops"]
    marks = sorted(range(len(loops)), key=lambda j: order(*loops[j][:4]))[:14]
    v = [columns(n, z, [y, a])[0] for n, a, z, y, _ in loops]
    chosen = [v[i] for i in marks]
    # Positive descent control. Reorder BEFORE Nielsen elimination, then
    # select fourteen primitive zero-image generators in that new basis.
    ordered = sorted(range(len(loops)), key=lambda j: order(*loops[j][:4]))
    _, kernel = x.nielsen([v[i] for i in ordered])
    control = [
        [(1 if j > 0 else -1) * (1 + ordered[abs(j) - 1]) for j in word] for word in kernel[:14]
    ]
    if len(control) != 14 or any(
        sum((1 if j > 0 else -1) * col[abs(j) - 1] for j in word)
        for col in zip(*v)
        for word in control
    ):
        raise ArithmeticError("kernel control")
    _, rank, torsion = summary(chosen)
    rest = sorted(set(range(len(loops))) - set(marks))
    a, b = [j + 1 for j in rest[:2]]
    word = commutator((a,), (b,))
    terms = [(k, c) for k, c in magnus(word, 2).items() if len(k) == 2]
    # The surviving letters map to two distinct free letters after contracting rotations.
    if len(terms) != 2 or any(j in marks for j in (a - 1, b - 1)):
        raise ArithmeticError("commutator")
    return dict(
        order=name,
        marks=[j + 1 for j in marks],
        nonzero=[i + 1 for i, col in enumerate(chosen) if any(col)],
        killed_rank=rank,
        target_torsion=torsion,
        remaining_image=record["rank"] - rank,
        kernel_at_eight=len(rest) - (record["rank"] - rank),
        binary={k: len(rest) + r["rank"] for k, r in rotations.items()},
        word=word,
        terms=terms,
        control=control,
        control_kernel=len(kernel) - 14,
    )


def filtration(graph, record):
    # At every threshold trace the original graph letters through the
    # component quotients. The final basis is a simultaneous section.
    n = record["centre"]
    result = []
    for k in range(6, 0, -1):
        vectors = []
        attached = 0
        survivors = set()
        for z, faces in sorted(graph.items()):
            reps, count = x.partition(faces, k)
            attached += count
            vectors.extend(columns(n, z, reps))
            survivors.update((a, z, reps[0]) for a in reps[1:])
        origins = {(a, z, y) for _, a, z, y, _ in record["loops"]}
        if not origins <= survivors or len(vectors) != record["levels"][str(k)]["rank"]:
            raise ArithmeticError("marked section")
        if summary(list(set(vectors)))[1:] != [
            record["rank"],
            [d for d in record["smith"] if d > 1],
        ]:
            raise ArithmeticError("image")
        result.append([k, attached, len(vectors), len(vectors) - record["rank"], len(origins)])
    return result


def run(times, inputs):
    graphs = x.extract(json.loads((x.NINE / "geometry.json").read_text())["full"])
    rotations = json.loads((x.SEVEN / "geometry.json").read_text())["rotations"]["relations"]
    if len(rotations["marked"]) != 14:
        raise ArithmeticError("marks")
    results = {}
    for r in json.loads((ARCHIVE / "digits.json").read_text())["complexes"]:
        n = r["centre"]
        if n not in CENTRES:
            continue
        start = perf_counter()
        graph = graphs[n]
        full = profile(n, graph, lambda *_: True)
        if full[2:] != [len(r["loops"]), r["rank"], [d for d in r["smith"] if d > 1]]:
            raise ArithmeticError("full")
        lose = {str(b): profile(n, graph, lambda u, e, v: v != b) for b in BASES}
        small = {k: profile(n, graph, lambda u, e, v: increment(u, e, v, k)) for k in (1, 2, 3)}
        # Reversing the ordering of an integral basis preserves the image.
        maps = observations(r["loops"][::-1])
        if x.smith(select(maps, BASES)) != r["smith"]:
            raise ArithmeticError("basis")
        marks = [
            marking(r, label, order, rotations["tiles"])
            for label, order in (
                ("near", lambda n, a, z, y: (abs(z - n), z, a, y)),
                ("far", lambda n, a, z, y: (-abs(z - n), z, a, y)),
            )
        ]
        # All COLUMNS of the unfilled graph compared with the final carrier.
        unfilled = sum(
            (columns(n, z, sorted({a for e in faces for a in e})) for z, faces in graph.items()), []
        )
        unique = list(set(unfilled) - {tuple([0] * 192)})
        if summary(unique)[1:] != full[3:]:
            raise ArithmeticError("attachment changed image")
        results[n] = dict(
            full=full,
            drop_source=lose,
            max_increment=small,
            markings=marks,
            filtration=filtration(graph, r),
            unfilled=len(unfilled),
            deleted=deletions(n, graph, full[2:]),
        )
        times[n] = perf_counter() - start
    return results


def parity(row):
    return sum((v & 1) << j for j, v in enumerate(row))


def layers(rows, width, depth=3):
    """Integer row lattice saturation, retaining certificates in input row coordinates."""
    current = [(list(r), [int(i == j) for j in range(len(rows))]) for i, r in enumerate(rows)]
    levels, witnesses = [], []
    for k in range(1, depth + 1):
        pivots = {}
        next_rows = []
        for v, y in current:
            m = parity(v)
            while m:
                j = m.bit_length() - 1
                if j not in pivots:
                    pivots[j] = m, v, y
                    break
                a, w, z = pivots[j]
                m ^= a
                v = [x - r for x, r in zip(v, w)]
                y = [x - r for x, r in zip(y, z)]
            if not m and any(v):
                next_rows.append(([i // 2 for i in v], y))
        now = [m for m, _, _ in pivots.values()]
        prev = levels[-1] if levels else []
        if len(basis(prev + now)) != len(now):
            raise ArithmeticError("non-nested filtration")
        if k > 1:
            span = prev.copy()
            for m, v, y in pivots.values():
                if len(basis(span + [m])) == len(span):
                    continue
                # A parity class orthogonal to the preceding constraints, detected here.
                echelon = sorted(basis(span))
                for i in range(width):
                    h = 1 << i
                    for a in echelon:
                        if (a & h).bit_count() % 2:
                            h ^= 1 << (a.bit_length() - 1)
                    if (h & m).bit_count() % 2:
                        break
                if any((h & a).bit_count() % 2 for a in span) or not (h & m).bit_count() % 2:
                    raise ArithmeticError("parity witness")
                if any(
                    sum(x * a for x, a in zip(y, col)) != v[j] << (k - 1)
                    for j, col in enumerate(zip(*rows))
                ):
                    raise ArithmeticError("dual witness")
                witnesses.append(dict(k=k, direction=h, functional=m, dual=y))
                span.append(m)
        levels.append(now)
        current = [(v, [2 * a for a in y]) for _, v, y in pivots.values()] + next_rows
    return levels, witnesses


def prepare(rows):
    # Split off unit pivots by integral column operations. The matrix of
    # these operations acts on every appended row in the same coordinates.
    n = len(rows[0])
    a = [list(r) for r in rows] + [[int(i == j) for j in range(n)] for i in range(n)]
    d = 0
    while d < min(n, len(rows)):
        pos = next(
            ((i, j) for i in range(d, len(rows)) for j in range(d, n) if abs(a[i][j]) == 1), None
        )
        if pos is None:
            break
        i, j = pos
        a[d], a[i] = a[i], a[d]
        for row in a:
            row[d], row[j] = row[j], row[d]
        # Eliminate the pivot column in the top block, then the pivot row.
        v = [x * a[d][d] for x in a[d]]
        for k in range(d + 1, len(rows)):
            if a[k][d]:
                a[k] = [x - a[k][d] * y for x, y in zip(a[k], v)]
        for row in a[len(rows) :]:
            if row[d]:
                for j in range(d + 1, n):
                    row[j] -= row[d] * v[j]
        d += 1
    rest = [r[d:] for r in a[d : len(rows)] if any(r[d:])]
    return d, rest, [r[d:] for r in a[len(rows) :]]


def append(state, extra):
    d, rest, matrix = state
    columns = list(zip(*matrix))
    mapped = [[sum(a * b for a, b in zip(row, col)) for col in columns] for row in extra]
    return [1] * d + x.smith(rest + mapped)


def lift(rows, vector, modulus):
    """Lift a solution modulo m to modulo 2m by binary linear elimination."""
    pivots = {}
    for r in rows:
        t, rem = divmod(sum(a * b for a, b in zip(r, vector)), modulus)
        if rem:
            raise ArithmeticError("bad input lift")
        m, rhs = parity(r), t & 1
        while m:
            i = m.bit_length() - 1
            if i not in pivots:
                pivots[i] = m, rhs
                break
            v, b = pivots[i]
            m ^= v
            rhs ^= b
        if not m and rhs:
            return None
    h = 0
    for i, (v, b) in sorted(pivots.items()):
        if (v & h).bit_count() % 2 != b:
            h |= 1 << i
    return [x + modulus * ((h >> i) & 1) for i, x in enumerate(vector)]


def rdic(times, inputs):
    results = {}
    for rec in json.loads((ARCHIVE / "digits.json").read_text())["complexes"]:
        n = rec["centre"]
        if n not in CENTRES:
            continue
        charts = observations(rec["loops"])
        width = len(rec["loops"])
        subsets = [s for k in range(1, 7) for s in combinations(BASES, k)]
        rows = {s: select(charts, s) for s in subsets}
        levels, evidence = {}, {}
        direct = {}
        for s in subsets:
            direct[s] = x.smith(rows[s])
            flags, witnesses = layers(rows[s], width)
            if list(map(len, flags)) != [
                sum(d % (2**k) != 0 for d in direct[s]) for k in (1, 2, 3)
            ]:
                raise ArithmeticError("Smith comparison")
            levels[s] = flags
            if witnesses:
                evidence[s] = witnesses
        jobs = [(s, (b,), tuple(sorted(s + (b,)))) for s in subsets for b in BASES if b not in s]
        failures = []
        for s, b, full in jobs:
            gap = [
                len(c) - len(basis(a + d)) for a, d, c in zip(levels[s], levels[b], levels[full])
            ]
            if gap[0] or min(gap) < 0:
                raise ArithmeticError("common lift")
            if any(gap):
                (w,) = evidence[full]
                y = [(w["direction"] >> j) & 1 for j in range(width)]
                joint = lift(rows[full], y, 2)
                a, d = (lift(rows[k], joint, 4) for k in (s, b))
                if (
                    a is None
                    or d is None
                    or lift(rows[full], joint, 4) is not None
                    or any(
                        sum(i * j for i, j in zip(r, sol)) % 8
                        for k, sol in ((s, a), (b, d))
                        for r in rows[k]
                    )
                ):
                    raise ArithmeticError("separate and common lifts")
                failures.append(
                    dict(
                        before=s, extra=b[0], gap=gap, joint_mod4=joint, first_mod8=a, second_mod8=d
                    )
                )
        t0 = perf_counter()
        check = [x.smith(rows[s] + rows[b]) for s, b, _ in jobs]
        t1 = perf_counter()
        states = {s: prepare(rows[s]) for s in subsets if len(s) < 6}
        t2 = perf_counter()
        updated = [append(states[s], rows[b]) for s, b, _ in jobs]
        times[n] = dict(direct=t1 - t0, setup=t2 - t1, append=perf_counter() - t2)
        if updated != check or updated != [direct[k] for _, _, k in jobs]:
            raise ArithmeticError("incremental Smith")
        # Store only additional independent functionals at each inclusion.
        flags = []
        for s in subsets:
            used, add = [], []
            for level in levels[s]:
                extension = []
                for v in level:
                    if len(basis(used + [v])) > len(used):
                        used.append(v)
                        extension.append(v)
                if len(level) != len(used):
                    raise ArithmeticError("reconstruction")
                add.append(extension)
            flags.append(dict(bases=s, extend=add, witnesses=evidence.get(s, [])))
        results[n] = dict(
            joins=len(jobs),
            failures=failures,
            flags=flags,
            residual_rows=sum(len(v[1]) for v in states.values()),
        )
    return results

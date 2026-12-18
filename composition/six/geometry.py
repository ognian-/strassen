"""Pascal inversion, compiler-dependent Gamma angles, and marked Walsh exchanges."""

from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, permutations

from ..cancellation import cones
from ..cycles import generators, graphs
from ..exchanges import boundaries
from ..gamma_geometry import GammaLaw
from ..geometry import basis
from ..lift import support
from ..ownership import inventory, measures, owners
from ..pascal_routes import rising
from ..recovery import SHAPE, TARGET
from ..route_words import _paths, commutator, inverse, magnus, reduce_word
from .matrix import hosts
from .walsh import build


def invert(intersections):
    result = list(intersections)
    for j in range(len(result).bit_length() - 1):
        for i in range(len(result)):
            if not (i >> j) & 1:
                result[i] -= result[i | (1 << j)]
    return result


def masks(rows):
    return [sum((r >> j & 1) << i for i, r in enumerate(rows)) for j in range(4)]


def pascal(n=4):
    orders = list(permutations(range(4)))
    panels = defaultdict(dict)
    for rows in combinations_with_replacement(range(16), n):
        data = masks(rows)
        report = measures(n, data)
        faces = tuple(report["intersections"])
        coeffs = inventory([tuple(r >> j & 1 for j in range(4)) for r in rows])
        if any(coeffs[tuple(i >> j & 1 for j in range(4))] != faces[i] for i in range(16)):
            raise ArithmeticError("wrong labelled coefficient")
        hist = invert(faces)
        if hist != [rows.count(i) for i in range(16)]:
            raise ArithmeticError("bad inversion")
        costs = []
        for order in orders:
            paid = 0
            remaining = n
            assigned = owners(data, order)
            for j in order:
                paid += remaining
                remaining -= assigned[j].bit_count()
            costs.append(paid)
        single = tuple(faces[i] for i in (1, 2, 4, 8))
        profile = tuple(report["h"])
        pairs = tuple(faces[i] for i in (3, 5, 6, 9, 10, 12))
        for name, key in (
            ("multiplicity", profile),
            ("single", single),
            ("both", single + profile),
            ("pairs", single + profile + pairs),
            ("faces", faces),
        ):
            item = panels[name].setdefault(key, [rows, costs, [0] * 24, 0, False])
            for i, c in enumerate(costs):
                item[2][i] += c
            item[3] += min(costs)
            if costs != item[1] and not item[4]:
                item[4] = rows
    out = {}
    for name, p in panels.items():
        out[name] = dict(
            classes=len(p),
            ambiguous=sum(bool(x[4]) for x in p.values()),
            regret=sum(min(x[2]) - x[3] for x in p.values()),
            example=next(((x[0], x[4]) for x in p.values() if x[4]), None),
        )
    # A collision with disjoint optimal order sets after adding two common rows.
    controls = []
    for rows in ((1, 6, 10, 13, 4, 8), (2, 5, 9, 14, 4, 8)):
        coeff = measures(6, masks(rows))
        costs = [
            sum(next((j + 1 for j, t in enumerate(o) if x >> t & 1), 4) for x in rows)
            for o in orders
        ]
        controls.append(
            dict(
                rows=rows,
                profile=coeff["h"],
                pairs=[x for i, x in enumerate(coeff["intersections"]) if i.bit_count() <= 2],
                best=min(costs),
                orders=[o for o, c in zip(orders, costs) if c == min(costs)],
            )
        )
    x, y = controls
    if any(x[k] != y[k] for k in ("pairs", "profile")) or set(x["orders"]) & set(y["orders"]):
        raise ArithmeticError("failed separating controls")
    # A row marker t^i retains the position that summing over rows loses.
    a = (1, 3, 6, 12)
    b = a[::-1]
    if measures(4, masks(a)) != measures(4, masks(b)):
        raise ArithmeticError("lost ambiguity")
    return dict(
        n=n,
        summary=out,
        controls=controls,
        position=[dict(rows=rows, owners=owners(masks(rows), orders[0])) for rows in (a, b)],
    )


def angles(law, z, w):
    polynomials = [law.degree_terms(u, v) for u, v in ((z, z), (w, w), (z, w))]
    out = {}
    for height in (2, 4, 8):
        xx, yy, xy = [
            sum(c * rising(law.total + d, 2 * height - 4) for d, c in enumerate(poly, 2))
            for poly in polynomials
        ]
        out[height] = xy**2 / (xx * yy) if xx * yy else None
        if xx * yy and not 0 <= out[height] <= 1:
            raise ArithmeticError("invalid pairing")
    return out


def observe(alpha, beta, common, z, w):
    def law(extra, links):
        return GammaLaw(
            list(alpha) + [1] * extra, list(beta) + [1] * extra, list(links) + [1] * extra
        )

    report = {len(alpha) + extra: angles(law(extra, common), z, w) for extra in (0, 3, 9)}
    original = law(0, common)
    return dict(
        alpha=alpha,
        beta=beta,
        common=common,
        z=list(z.items()),
        w=list(w.items()),
        degrees=original.degree_terms(z, w),
        squared=report,
        independent=angles(law(0, [0] * len(common)), z, w),
    )


def matrix_angles(cache, compiler):
    results = []
    for name, h in hosts(cache):
        run = compiler[name]
        for edit in run["winners"]:
            trial = list(h)
            for i, f in zip(edit["slots"], edit["replacement"]):
                trial[i] = f
            before, after = (graphs(SHAPE, tuple(map(support, t)), TARGET) for t in (h, trial))
            for o, (g1, g2) in enumerate(zip(before, after)):
                cycles = [
                    {(i, j): v for (i, j), v in z.items() if i < j and v}
                    for z in generators(g1 | g2)
                ]
                for i, j in combinations(range(len(cycles)), 2):
                    for axis, (a, b) in enumerate(zip(run["original"], edit["stages"])):
                        left, right = cones(a["wires"]), cones(b["wires"])
                        common = [len(x & y) for x, y in zip(left, right)]
                        result = observe(
                            list(map(len, left)),
                            list(map(len, right)),
                            common,
                            cycles[i],
                            cycles[j],
                        )
                        results.append(
                            dict(
                                host=name,
                                slots=edit["slots"],
                                axis=axis,
                                output=o,
                                chords=(i, j),
                                **result,
                            )
                        )
    return results


def walsh_angles():
    z = {(0, 1): 1, (1, 2): 1, (0, 2): -1}
    w = {(0, 1): 1, (1, 3): 1, (0, 3): -1}
    result = []
    for d in (2, 3, 4):
        n = 1 << d

        def forms(order):
            p = build((("butterfly", 1),) * d, order)
            data = [None] + [tuple(int(i == j) for i in range(n)) for j in range(n)]
            for a, b, k in p.ops:
                data.append(tuple(x + (y if b > 0 else -y) for x, y in zip(data[a], data[abs(b)])))
            return cones(data[1:])

        v = tuple(range(d))
        a = forms(v)
        for k in range(d - 1):
            b = forms(v[:k] + (k + 1, k) + v[k + 2 :])
            links = [len(x & y) for x, y in zip(a, b)]
            if set(links) != {2 * n - 1 - (2 << k)}:
                raise ArithmeticError("wrong shared stage")
            result.append(
                dict(n=n, swap=k, **observe(list(map(len, a)), list(map(len, b)), links, z, w))
            )
    return result


def quotient(words, filled):
    """Eliminate faces against distinct chords, from leaves of the dual tree."""
    rel = {i: w for i, w in enumerate(words) if i in filled}
    images = list(words)

    def replace(word, edge, value):
        return reduce_word(
            y
            for x in word
            for y in ((x,) if abs(x) != edge else value if x > 0 else inverse(value))
        )

    while rel:
        counts = Counter(abs(x) for w in rel.values() for x in w)
        if not counts:
            break
        # A chord occurring only once among all remaining relations is free
        # to solve for. For the closed sphere omit one redundant boundary.
        edge = next((x for x, c in counts.items() if c == 1), None)
        if edge is None:
            if len(filled) != len(words):
                raise ArithmeticError("lost boundary")
            rel.pop(max(rel))
            continue
        i = next(i for i, w in rel.items() if edge in w or -edge in w)
        row = rel.pop(i)
        pos = next(i for i, x in enumerate(row) if abs(x) == edge)
        tail = row[pos + 1 :] + row[:pos]
        value = inverse(tail) if row[pos] > 0 else tail
        images = [replace(w, edge, value) for w in images]
        rel = {i: replace(w, edge, value) for i, w in rel.items()}
    if any(images[i] for i in filled):
        raise ArithmeticError("unfilled relation")
    return images


def exchange(evidence):
    vertices, edges, loops, words = boundaries()
    for order in vertices:
        build((("butterfly", 1),) * 4, order).check()
    marks = _paths(evidence)
    data = []
    for p, loop, w in zip(marks, loops, words, strict=True):
        changed = sorted({x for v in loop for x, y in zip(v, loop[0]) if x != y})
        data.append(
            dict(
                generator=p["generator"], transport=p["transport"], axes=changed, word=w, loop=loop
            )
        )
    counts = {}
    for tile in (2, 3, 4):
        filled = {
            i for i, row in enumerate(data) if len(row["loop"]) == 5 or max(row["axes"]) < tile
        }
        images = quotient(words, filled)
        cols = [sum(1 << (abs(x) - 1) for x in w) for w in images if w]
        rank = len(edges) - len(vertices) + 1 - min(len(filled), len(loops) - 1)
        if len(basis(cols)) != rank:
            raise ArithmeticError("wrong residual rank")
        active = [w for w in images if w]
        example = commutator(*active[:2]) if active else ()
        counts[1 << tile] = dict(
            filled=len(filled),
            free_rank=rank,
            images=images,
            nonzero_degree_two=[(w, n) for w, n in magnus(example, 2).items() if len(w) == 2],
        )
    return dict(
        vertices=len(vertices),
        edges=len(edges),
        verified=evidence is not None,
        marks=data,
        tile=counts,
    )


def run(cache, compiler, evidence):
    rows = matrix_angles(cache, compiler)
    return dict(pascal=pascal(), exchange=exchange(evidence), walsh=walsh_angles(), matrix=rows)

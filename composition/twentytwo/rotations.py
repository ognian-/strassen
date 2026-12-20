"""Deleting clades, retaining ties and testing actual common executable trees."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twenty.rotations import a, jobs


def cycles():
    A, B, C, D = [a.label(a.shapes(4)[i % 2], i * 4) for i in range(4)]
    yield [(((A, B), C), D), ((A, (B, C)), D), (A, ((B, C), D)), (A, (B, (C, D))), ((A, B), (C, D))]
    e, f, g, h, i, j = [(0, 1), ((2, 3), 4), ((5, 6), 7), (8, 9), ((10, 11), 12), ((13, 14), 15)]
    L, R = [((e, f), g), (e, (f, g))], [((h, i), j), (h, (i, j))]
    yield [(L[x], R[y]) for x, y in [(0, 0), (1, 0), (1, 1), (0, 1)]]


def extra():
    for face in cycles():
        for h, p, q, _ in list(a.cases())[::8]:
            for t, v in zip(face, face[1:] + face[:1]):
                l, r = (set(a.p.clades(x)[:-1]) for x in [t, v])
                assert len(l & r) == 29
                yield h, p, q, l, r, None


def check(p, q, z, base, path):
    # Ordered edges form a rooted tree, with signed mask moves executable
    # in either direction. Re-root at the zero terminal for synthesis.
    seen = {0}
    left = list(path)
    moves = []
    while left:
        for x, y in left:
            if x in seen or y in seen:
                break
        else:
            raise ArithmeticError("disconnected")
        left.remove([x, y])
        if y in seen:
            x, y = y, x
        assert y not in seen
        m = min(m for m in base if (m & x) in [0, m] and a.normalize(16, x ^ m) == y)
        # Flip the signed form by a single addition in the half-scaled frame.
        flip = 1 if (x ^ m) == y else -1
        assert all(
            flip * ((1 - 2 * (x >> i & 1)) + (2 if x & m else -2) * (m >> i & 1))
            == 1 - 2 * (y >> i & 1)
            for i in range(16)
        )
        moves.append([x, y, m])
        seen.add(y)
    assert {p, q, z} <= seen
    return moves


def run(times, inputs):
    work = list(jobs()) + list(extra())
    lines = []
    for _, p, q, l, r, _ in work:
        lines.append(" ".join(map(str, [p, q, *(l - r), *(r - l), *sorted(l & r)])) + "\n")
    with TemporaryDirectory() as d, ThreadPoolExecutor(4) as pool:
        exe = a.build(d, "rotations", Path(__file__).parent)

        def batch(i):
            return [
                list(map(int, l.split()))
                for l in check_output(
                    [exe], input="".join(lines[i : i + 4]), text=True
                ).splitlines()
            ]

        rows = sum(pool.map(batch, range(0, len(lines), 4)), [])
    records = []
    for (h, p, q, l, r, _), row in zip(work, rows, strict=True):
        assert sum(row[9:12]) == 2450
        examples = []
        it = iter(row[12:])
        for category, total in enumerate(row[9:12]):
            z, ref = next(it), next(it)
            paths = [[[next(it), next(it)] for _ in range(next(it))] for b in (l, r)]
            if total:
                prices = list(map(len, paths))
                assert category == (0 if prices[0] != prices[1] else 1 if ref > prices[0] else 2)
                examples.append([z, ref, *[check(p, q, z, b, w) for b, w in zip((l, r), paths)]])
            else:
                examples.append([])
        assert not list(it)
        records.append([*row[3:12], examples])
    for i, key in enumerate(["common", "repairs", "save"]):
        times[key] = sum(row[i] for row in rows) * 1e-6
    # A fixed fourth terminal around each filled face. Exact common price
    # on all boundary graphs and on their shared clades.
    with TemporaryDirectory() as d:
        exe = a.build(d, "faces_tree", Path(__file__).parent)

        def solve(p, q, graphs, z=-1):
            text = "".join(" ".join(map(str, [p, q, z, len(g), *sorted(g)])) + "\n" for g in graphs)
            return [
                list(map(int, l.split()))
                for l in check_output([exe], input=text, text=True).splitlines()
            ]

        return loops(work, lines, records, solve)


def loops(work, lines, records, solve):
    faces = []
    cursor = 448
    for face in cycles():
        for _ in list(a.cases())[::8]:
            r = records[cursor : cursor + len(face)]
            part = work[cursor : cursor + len(face)]
            h, p, q = part[0][:3]
            common = set.intersection(*(v[3] for v in part))
            graphs = [v[3] for v in part] + [common]
            costs = solve(p, q, graphs)
            zs = [z for z in range(32768) if (p ^ z).bit_count() == (q ^ z).bit_count() == 8]
            const = [(z, row) for z, row in zip(zs, zip(*costs)) if len(set(row[:-1])) == 1]
            pts = [(z, row) for z, row in const if row[-1] > row[0]]
            z, ref, *_ = r[0][9][1] or r[0][9][0] or r[0][9][2]
            z = pts[0][0] if pts else z
            paths = []
            for b, x, c in zip(graphs, solve(p, q, graphs, z), costs):
                assert len(x) == 2 * c[zs.index(z)]
                paths.append(check(p, q, z, b, [x[i : i + 2] for i in range(0, len(x), 2)]))
            faces.append(
                dict(
                    start=cursor,
                    number=len(face),
                    same=len(const),
                    no_common=len(pts),
                    terminal=z,
                    paths=paths,
                )
            )
            cursor += len(face)
    assert cursor == len(work)
    return dict(
        records=records,
        faces=faces,
        totals=list(map(sum, zip(*(r[:9] for r in records[:448])))),
        extra=list(map(sum, zip(*(r[:9] for r in records[448:])))),
    )

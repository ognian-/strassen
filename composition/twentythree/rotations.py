"""Recover a signed attaining tree for every nonempty intersection of a square."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentytwo.rotations import a, check, extra


def price(exe, p, q, requests):
    text = "".join(
        " ".join(map(str, [p, q, z, len(g), *sorted(g)])) + "\n" for g, z in requests
    )
    rows = check_output([exe], input=text, text=True).splitlines()
    return [list(map(int, r.split())) for r in rows]


def run(times, inputs):
    h, p, q, *_ = list(extra())[28]
    graphs = [t[3] for t in list(extra())[28:32]]
    sets = {
        m: set.intersection(*(g for i, g in enumerate(graphs) if m >> i & 1))
        for m in range(1, 16)
    }
    zs = [z for z in range(32768) if (p ^ z).bit_count() == (q ^ z).bit_count() == 8]
    out = []
    with TemporaryDirectory() as d:
        exe = a.build(d, "faces_tree", Path(__file__).parents[1] / "twentytwo")
        table = price(exe, p, q, [(s, -1) for s in sets.values()])
        for j, z in enumerate(zs):
            if not (
                len({table[i - 1][j] for i in [1, 2, 4, 8]}) == 1
                and table[-1][j] > table[0][j]
            ):
                continue
            rows = price(exe, p, q, [(s, z) for s in sets.values()])
            subs = []
            for m, row in enumerate(rows, 1):
                assert len(row) == 2 * table[m - 1][j]
                path = check(
                    p, q, z, sets[m], [row[i : i + 2] for i in range(0, len(row), 2)]
                )
                subs.append([m, len(path), path])
            bad = [m for m, n, _ in subs if n > table[0][j]]
            minimal = [m for m in bad if not any(t != m and t & m == t for t in bad)]
            edge = []
            for i, g in enumerate(graphs):
                t = graphs[(i + 1) % 4]
                assert len(g - t) == len(t - g) == 1
                path = subs[(1 << i) - 1][2]
                # Surviving wires must retain their whole ancestral path.
                keep = {0}
                for x, y, r in path:
                    if x in keep and r in t:
                        keep.add(y)
                edge.append(
                    [
                        *sorted(g - t),
                        *sorted(t - g),
                        len(keep) - 1,
                        sorted({p, q, z} - keep),
                    ]
                )
            out.append(
                dict(
                    h=h,
                    p=p,
                    q=q,
                    z=z,
                    graphs=list(map(sorted, graphs)),
                    subsets=subs,
                    minimal=minimal,
                    transport=edge,
                )
            )
    assert len(out) == 16
    return out

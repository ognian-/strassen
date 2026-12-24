"""Search the complete 20-bit code after moving one or both trit addresses."""

from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyone.rival import events, get, graph
from .common import old


def project(rows, i, L, R):
    return sorted(
        {
            (
                x % 3 + 3 * (x // (3 * L) % 3 == i),
                y % 9 + 9 * (y // (9 * R) % 3 == i),
                a,
                b,
            )
            for (x, y, a, b), _ in rows
        }
    )


def verify(E, z):
    a, b = [
        graph([(t, 1) for t in r], 2, *[[v for j, v in z if j == h] for h in (0, 1)])
        for r in E
    ]
    return [
        sorted((i, j) for i, j in p if i in G and j in G and G[i] != G[j])
        for (_, p), (G, _) in [(a, b), (b, a)]
    ]


def run(times, inputs):
    data = get("rival")["data"]
    E = [events(s, 27, 81, z[1]) for s, z in zip((-1, 1), data)]
    O, _ = old("rival")
    keys = list(product([-1, 0, 1, 2], (1, 3), (1, 3)))
    samples = [[project(e, *t) for e in E] for t in keys]
    text = [[len(O), len(keys)], *O]
    for g in samples:
        for h in g:
            text.extend([[len(h)], *h])
    controls = {t: [] for t in keys}
    with TemporaryDirectory() as d:
        exe = Path(d) / "trits"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(__file__).with_name("trits.cpp"),
                "-o",
                exe,
            ]
        )
        rows = check_output(
            [exe], input="".join(" ".join(map(str, h)) + "\n" for h in text), text=True
        )
    for row in rows.splitlines():
        j, n, *ids = map(int, row.split())
        assert len(ids) == n
        z = [O[k] for k in ids]
        assert all(verify(samples[j], z))
        controls[keys[j]].append(ids)
    assert sum(len(v) for (i, l, r), v in controls.items() if l == r == 1) == 12
    # Second lift, freeze all 20-bit winners before changing the requested place.
    held = [events(s, 81, 243, z[1]) for s, z in zip((-1, 1), data)]
    log = []
    for j, (i, l, r) in enumerate(keys):
        G = [project(e, i, l, r) for e in held]
        assert G == samples[j]
        S = controls[i, l, r]
        changes = []
        for a, b in [(l * 3, r), (l, r * 3), (l * 3, r * 3)]:
            R = [project(e, i, a, b) for e in held]
            changes.append(sum(all(verify(R, [O[k] for k in ids])) for ids in S))
        log.append([[i, l, r], len(S), S[:2], changes])
    return {"cuts": O, "trits": log}

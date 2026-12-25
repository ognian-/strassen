"""Minimum colours and deletion-critical specifications on six names."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory


def run(times, inputs):
    with TemporaryDirectory() as d:
        exe = Path(d) / "q"
        check_output(
            ["g++", "-O3", "-std=c++20", Path(__file__).with_suffix(".cpp"), "-o", exe]
        )
        lines = check_output([exe], text=True).splitlines()
    census = []
    top = []
    edges = [(i, j) for j in range(2, 6) for i in range(j)]
    for s in lines:
        if s[0] == "=":
            census.append(list(map(int, s.split()[1:])))
            continue
        i = int(s.split()[1])
        used = [(0, 1)]
        for t, e in enumerate(edges):
            trit = i // 3**t % 3
            assert trit != 1
            if trit:
                used.append(e)
        adj = [[v for v in range(6) if tuple(sorted((u, v))) in used] for u in range(6)]
        assert sorted(map(len, adj)) == [3, 3, 3, 3, 3, 5]
        top.append([i, next(j for j, v in enumerate(adj) if len(v) == 5)])
    assert sum(row[-2] for row in census) == 3**14
    return {"census": census, "top": top}

"""Simultaneous complementary-minor test after four lost coordinates."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentyeight import fox as f


def source():
    s = (f.HERE / "fox.cpp").read_text()
    s = s[: s.index("      for (int stage")]
    for a, b in [
        ("M = 18, D = 1 << 18", "M = 20, D = 1 << 20"),
        ("by[8]", "by[10]"),
        ("by[7]", "by[9]"),
        ("m == 7", "m == 9"),
        ("k <= 7", "k <= 9"),
        ("7 * P * P", "9 * P * P"),
        ("seven rows", "nine rows"),
        ("two-row", "four-row"),
    ]:
        s = s.replace(a, b)
    return (
        s
        + """
      // A maximal puncture either removes four original rows or three
      // originals and one of the two new types.
      for (int skip : by[4]) {
        if ((skip >> 18) == 3) continue;
        rank0 = 0;
        fill(pivot, pivot + N, 0);
        int trials = 0;
        for (int k : order) if ((by[9][k] & skip) == skip) {
          trials++;
          add(k);
          if(rank0 == N) break;
        }
        cout << a << " " << b << " " << skip << " " << rank0 << " " << trials << endl;
      }
    }
}
"""
    )


def run(times, inputs):
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    data = f.images(planes)
    for plane, acts in zip(planes, data):
        for v, cols in zip(plane, acts):
            for i, r in enumerate(cols):
                r.extend([int(i == j) * v[j] for j in (0, 3)])
    with TemporaryDirectory() as d:
        path = Path(d) / "fox"
        cpp = path.with_suffix(".cpp")
        cpp.write_text(source())
        check_output(["g++", "-std=c++17", "-march=native", "-O3", cpp, "-o", path])
        out = check_output([path], text=True, input=f.payload(data))
    hist = Counter()
    lost = []
    for row in out.splitlines():
        a, b, mask, rank, n = map(int, row.split())
        hist[a, b, mask >> 18, rank] += 1
        if rank < 441:
            assert n == 4368
            lost.append([a, b, [j for j in range(20) if mask >> j & 1], rank])
    assert sum(hist.values()) == 3 * (3060 + 2 * 816)
    return dict(counts=sorted(hist.items()), exceptions=lost)

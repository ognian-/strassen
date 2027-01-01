"""Price a single unforced commitment and try two-way placement on all 12 designs."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven.rightsets import read
from ..sixty.rightsets_eml import Graph, inspect, lv
from .rightsets_common import emit


def build(g, W, row):
    A = Graph(g, W, row["codes"])
    ranks = {x: j for j, x in enumerate(A.G)}
    nodes = sorted(g.nodes)
    Q = [
        [ranks[A.root(nodes[t])], j] for t, j in row["trial"]["pins"] if j in A.reverse
    ]
    return A.input + [str(len(Q)), *[" ".join(map(str, v)) for v in Q]], len(Q)


def decode(line, count):
    it = iter(map(int, line.split()))
    fixed, pending = next(it), next(it)
    tests = []
    for _ in range(4):
        x, n = next(it), next(it)
        trial = []
        for j in range(n + 1):
            c, b, w = next(it), next(it), next(it)
            assert b == fixed + int(j == n) + w
            trial.append([c, b, [next(it) for _ in range(w)]])
        tests.append([x, trial])
    cap, head = next(it), next(it)
    assert head <= count
    bills = [next(it) for _ in range(9)]
    pins = [[next(it), next(it)] for _ in range(next(it))]
    assert next(it, None) is None
    return {
        "paid": fixed,
        "pressure": tests,
        "pending": pending,
        "restored": [count, cap, head],
        "sizes": bills,
        "pins": pins,
    }


def run():
    old = read("rightsets_eml", 60)["options"]
    g = lv.extend()
    W = {x: lv.name(g, x) for x in g.nodes}
    text = []
    count = []
    for row in old:
        L, n = build(g, W, row)
        text.extend(L)
        count.append(n)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "design"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O1",
                "-march=native",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ]
        )
        result = check_output([str(exe)], input="\n".join(text) + "\n", text=True)
    records = []
    for line, n, row in zip(result.splitlines(), count, old, strict=True):
        item = decode(line, n)
        report = inspect(g, W, row["codes"], item["pins"], row["goal"])
        assert report["size"] <= min(item["sizes"])
        print(
            row["goal"],
            item["sizes"],
            item["restored"],
            sum(b > 128 for _, L in item["pressure"] for _, b, _ in L),
            flush=True,
        )
        records.append({"goal": row["goal"], "physical": report, **item})
    assert len(records) == 12
    return records


if __name__ == "__main__":
    emit(run)

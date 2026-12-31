"""The same live 538 stock with three different midpoint debts."""

import json
from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.pricecut import FILE
from ..fiftynine.freecut import problem
from ..fiftyseven import outwalk as o
from .choicesbase import emit


def replay(p, root, row, price):
    l, cap, target, n, m, *tail = row
    f = tail[n + m :]
    steps = [f[j : j + 4] for j in reversed(range(0, len(f), 4))]
    h = set(root[2])
    d = Counter(root[3])
    _, protect, fixed = p
    idx = 5
    charge = 0

    def legal(q):
        a, b = o.s.sides(q)
        return h.issuperset(a) and not set(map(o.s.column, b)) & set(
            map(o.s.column, h - set(a))
        )

    def apply(q):
        assert legal(q)
        a, b = o.s.sides(q)
        o.s.axis(*o.s.label(*q))
        h.difference_update(a)
        h.update(b)
        assert len(h) == len(set(map(o.s.column, h)))

    for op in steps:
        assert idx == 5 and not legal(fixed[idx])
        x, y, u = o.s.label(*op)
        assert not {x, y}.intersection(protect)
        charge += 1 + (1 if op[0] == 2 else -1) * price.get((min(x, y), max(x, y)), 0)
        if op[0] == 2:
            want = o.s.sides(fixed[idx])[0]
            assert not h.issuperset(want) and not {x, y}.intersection(want)
            assert not d[x] and not d[y]
            d[u] += 1
        else:
            assert d[u] > 0
            d[u] -= 1
        apply(op)
        while idx < 16 and legal(fixed[idx]):
            apply(fixed[idx])
            idx += 1
    assert target == idx and charge == cap
    assert sorted(h) == tail[:n] and sorted(d.elements()) == tail[n : n + m]
    assert idx >= 6 if l else bool({2868793, 2871097} & h)
    return [l, cap, target, tail[:n], tail[n : n + m], steps]


def run():
    p, _, (paid, _), _ = o.jobs()
    stock = o.s.history(*p, paid)["slots"]
    k, before, debt = stock[30]
    assert k == 5 and not debt
    after = set(before)
    after.remove(2871097)
    after.remove(2873145)
    after.add(2869817)
    jobs = [
        [119073, 52, sorted(before), []],
        [137714, 54, sorted(after), [2871097]],
        [132356, 52, sorted(after), [2868793]],
        [63739, 44, sorted(after), [3282608]],
    ]
    limits = [10000, 100000, 100000, 40000]
    data = problem() + "\n"
    for (_, _, h, z), cap in zip(jobs, limits, strict=True):
        data += " ".join(map(str, [cap, len(h), len(z), *h, *z])) + "\n"
    with TemporaryDirectory() as d:
        prog = Path(d) / "prices"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O1",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(prog),
            ]
        )
        lines = check_output([str(prog)], input=data, text=True).split("-\n")
    assert lines.pop() == ""
    price = {(a, b): z for a, b, z in json.loads(FILE.read_text())["price"]}
    for job, block in zip(jobs, lines, strict=True):
        layers = []
        walks = []
        for r in block.splitlines():
            sym, *v = r.split()
            row = list(map(int, v))
            if sym == "l":
                layers.append(row)
            else:
                assert sym == "w"
                walks.append(replay(p, job, row, price))
        job.extend([layers, walks])
    return {"roots": jobs, "limits": limits}


if __name__ == "__main__":
    emit(run)

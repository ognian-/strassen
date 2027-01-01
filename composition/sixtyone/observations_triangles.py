"""When several shared requests become private on the same budget assignment."""

import subprocess
from collections import Counter
from itertools import product
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftynine.nine import FULL, TARIFF, box, children, decode, nonzero, orbit, unique
from ..fiftyseven.choicesbase import past
from ..sixty.observations_design_triangle import fixed
from .observations import emit


def replay():
    out = []
    for d in [
        fixed(),
        next(r for r in past(59, "interior")["controllers"] if r["parents"] == 23),
    ]:
        T = []
        for p, q in d["paths"]:
            p, q = tuple(map(decode, p)), tuple(map(decode, q))
            assert all(
                a.bit_count() == 2 and b.bit_count() == 3 and a & b == a
                for a, b in zip(p, q, strict=True)
            )
            T.append((p, q))
        P = sorted({p for p, _ in T})
        assert [len(T), len(P)] == [d["leaves"], d["parents"]]
        m = unique(P)
        assert m is not None
        mult = Counter(sum(box(q) >> j & 1 for _, q in T) for j in range(729))
        assert not mult[0]
        out.append(
            [
                len(P),
                len(T),
                [(box(p) & m).bit_count() for p in P],
                sorted(mult.items()),
            ]
        )
    return out


def tasks():
    data = past(59, "nine")
    for label, words, prices, extra in data["other"]:
        yield [label, sum(prices), extra], tuple(map(tuple, words)), [(-1,) * 9]
    w = tuple(map(tuple, data["difficult"]["parents"]))
    high = TARIFF[48]
    owners = [[i for i, p in enumerate(w) if box(p) >> j & 1] for j in high]
    assert list(map(len, owners)) == [3] * 9
    size, keep = orbit(w)
    assert size == 36
    yield [], w, [x for x in product(*owners) if keep(x)]


def inputs(rows):
    out = [str(len(rows))]
    seen = {}
    for info, w, assignments in rows:
        mask = unique(w)
        assert mask and all(mask & box(p) for p in w)
        for p in w:
            if p not in seen:
                t = []
                union = 0
                for leaf in children(p):
                    line = list(nonzero(leaf))
                    union |= leaf
                    t.append(" ".join(map(str, [len(line), *line])))
                assert len(t) == 64 and union == box(p) and not union & ~FULL
                seen[p] = "\n".join(t)
            out.append(seen[p])
        depth = int(bool(info) and info[1] >= 47)
        out.append(" ".join(map(str, [len(assignments), depth, *TARIFF[48]])))
        out.extend(" ".join(map(str, t)) for t in assignments)
    return "\n".join(out) + "\n"


def run():
    task = list(tasks())
    with TemporaryDirectory() as d:
        path = Path(d) / "budget"
        subprocess.run(
            [
                "c++",
                "-std=c++20",
                "-O2",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                path,
            ],
            check=True,
        )
        result = iter(
            subprocess.check_output([path], text=True, input=inputs(task)).splitlines()
        )
    regular = []
    difficult = []
    hist = Counter()
    for data, _, assignments in task:
        for x in assignments:
            s, a, b, c, *q = map(int, next(result).split())
            assert 0 <= s <= 5 and a + b + c == comb(8 + s, 8)
            row = [s, a, b, c, q[:-1] if c else [], q[-1]]
            if data:
                assert s + data[1] == 49
                regular.append([*data, row])
            else:
                difficult.append([x, row])
            hist[int(bool(data)), 49 - s, 2 if c else int(bool(b))] += 1
    assert next(result, None) is None
    return {
        "controls": replay(),
        "summary": [[*k, v] for k, v in sorted(hist.items())],
        "regular": regular,
        "difficult": difficult,
    }


if __name__ == "__main__":
    emit(run)

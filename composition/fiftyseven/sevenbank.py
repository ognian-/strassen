"""Replay both modes on every orientation and lift the failed menu choices."""

import json
from collections import Counter
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..fiftysix.trianglebank import steps
from ..fortyseven.common import get
from ..liv_pilot.punctures import cells, conjugacy, necklace, ray_reader, reduce_word
from . import symfaces, threefold

REQUIRES = ("symfaces", "threefold")

# Each sector has 36 sites through layer six. The low bit comes first.
ROTATING = (
    (13651536336912383, 3602879701896396544, 1787929052066938912, 0),
    (27281632264205, 18446726481574362880, 18442242686527209439, 16777215),
    (18446744005023834111, 228698418679295, 9223369837831454720, 48),
)
EARLY = (
    (4360662074261503, 12934337949167779584, 788129938849857568, 0),
    (68719493517, 18446726513991614208, 18442240474187038719, 16769023),
    (16140900995776380991, 6984097859765759, 18446744073709486080, 57599),
    (16786041650987139071, 1206948203165908736, 13510798931329024, 0),
)
FINAL = (
    (17873658905362431, 12862280355180183296, 788129938044551200, 0),
    (2267742732685, 18446726513991614208, 18442240474187038719, 16769023),
    EARLY[2],
    (16786041650987139071, 1206948203165908736, 301741175080943616, 0),
)


def unpack(words):
    u = sum(v << (64 * j) for j, v in enumerate(words))
    assert u.bit_length() <= 216 and u.bit_count() == 108
    return [1 + (i // 36) * 49 + i % 36 for i in range(216) if u >> i & 1]


def banks(n):
    if n == 6:
        return [threefold.bank(6, threefold.base())]
    assert n == 7
    a, b, c = ([unpack(w) for w in t] for t in (ROTATING, EARLY, FINAL))
    assert {tuple(t) for t in threefold.bank(n, a[0])} == {tuple(t) for t in a}
    return [a, b, c]


def feed(n, extra=()):
    s = [*banks(n), *extra]
    out = [[6 * n * n, len(s)], *symfaces.site_table(n)]
    for bank in s:
        out.append([len(bank)])
        for p in bank:
            out.append([len(p), *p])
    return "".join(" ".join(map(str, row)) + "\n" for row in out)


def lift(n, code, g):
    word = []
    for _ in range(3 * n - (n == 7)):
        code, x = divmod(code, 3)
        word.append(x)
    if n == 7:
        word.append(21 - sum(word))
    assert code == 0 and Counter(word) == {0: n, 1: n, 2: n}
    u = (0, 0)
    out = []
    s, image = list(symfaces.actions())[g]
    for j in word[::-1]:
        a, b = ((1, 0), (0, 1), (-1, -1))[j]
        v = u[0] + a, u[1] + b
        out.append(tuple(map(image, (u, v)[::s])))
        u = v
    assert u == (0, 0)
    return tuple(out[::s])


def circuits(first):
    bag = Counter(first)

    def visit(path, x):
        if len(path) == len(first):
            assert x == (0, 0)
            yield path
            return
        for e in bag:
            if e[0] == x and bag[e]:
                bag[e] -= 1
                yield from visit(path + (e,), e[1])
                bag[e] += 1

    return list(visit((), (0, 0)))


def collision(readings, targets):
    seen = {}
    for i, r in enumerate(readings):
        j = seen.setdefault(r, i)
        if targets[j] != targets[i]:
            return [j, i]
    return None


def explain(n, bank, tag, code, g, h, f):
    paths = circuits(lift(n, code, g))
    cycles = [necklace(t) for t in paths]
    assert (len(paths), len(set(cycles))) == (h, f)
    full = [c[0] for c in cells(n)]
    reader = ray_reader(n, full)
    actual = list(map(reader, paths))

    def conflict(readings):
        return [collision(readings, paths), collision(map(conjugacy, readings), cycles)]

    assert not any(conflict(actual))
    single = []
    for k in sorted({abs(x) for r in actual for x in r}):
        reduced = [reduce_word(x for x in r if abs(x) != k) for r in actual]
        if any(conflict(reduced)):
            single.append(k)
    misses = []
    for sites in bank:
        read = ray_reader(n, [full[k - 1] for k in sites])
        misses.append(conflict(list(map(read, paths))))
    end = len(bank)
    first = [next((j for j, x in enumerate(misses) if not x[k]), end) for k in range(2)]
    joint = next((j for j, x in enumerate(misses) if not any(x)), end)
    must = next((j for j, s in enumerate(bank) if set(single) <= set(s)), end)
    assert {
        "failure": joint == end,
        "earlier": first[1] < joint,
        "larger": must < joint,
    }[tag]
    return {
        "case": tag,
        "code": code,
        "symmetry": g,
        "free": f,
        "words": ["".join("END"[i] for i in steps(t)) for t in paths],
        "required": single,
        "collision": misses,
        "first": [*first, joint, must],
    }


def finish(n, ref, raw, inputs, additional=()):
    result = [{"panels": p, "controls": []} for p in [*banks(n), *additional]]
    it = iter(raw.splitlines())
    for line in it:
        tag, *z = line.split()
        if tag == "total":
            assert list(map(int, z)) == ref["base"][3:5]
            break
        idx, *args = map(int, z)
        r = result[idx]
        r["controls"].append(explain(n, r["panels"], tag, *args))
    walks, tables, amb, traffic = ref["base"][1:5]
    extra = walks - traffic
    assert extra == tables - amb
    for r in result:
        for key in ("based", "free", "both", "single"):
            row = list(map(int, next(it).split()))
            p = len(r["panels"]) + 1
            assert len(row) == 2 * p and [sum(row[:p]), sum(row[p:])] == [amb, traffic]
            row[0] += extra
            row[p] += extra
            r[key] = {"walks": row[p:], "tables": row[:p]}
        assert r["based"] == r["both"]
    assert not list(it)
    if n == 6:
        old = get("threefold", inputs)
        for key in ("panels", "based", "free", "both"):
            assert result[0][key] == old[key]
    else:
        assert [r["both"]["tables"][-1] for r in result] == [2898, 15, 0] + [0] * len(
            additional
        )
    return {"n": n, "results": result}


def run(times, inputs):
    return replay(inputs)


def replay(inputs, extra=()):
    ref = get("symfaces", inputs)
    out = []
    with TemporaryDirectory() as h:
        f = symfaces.build(h)
        r = Path(h) / "records"
        exe = Path(h) / "pricing"
        execute(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                str(Path(__file__).with_name("_sevenbank.cpp")),
                "-o",
                str(exe),
            ],
            check=True,
        )
        for n in (7,) if extra else (6, 7):
            census = symfaces.parse(
                n, check_output([str(f), str(r)], input=symfaces.feed(n), text=True)
            )
            assert json.loads(json.dumps(census)) == ref[n - 3]
            raw = check_output([str(exe), str(r)], input=feed(n, extra), text=True)
            out.append(finish(n, census, raw, inputs, extra))
    return out

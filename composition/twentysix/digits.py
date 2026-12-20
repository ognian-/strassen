"""Survival of all 170 marked depth-three sextuples under a second loss."""

from collections import Counter
from itertools import chain
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from zlib import compress, decompress

from ..nine.matrix import build
from ..twelve import digits as route
from ..twentyfive.digits import bits, textrows
from ..twentyfour import digits as old
from .common import get

u = old.u


def words():
    a = get("digits")
    b = a["results"]["3"]
    v = decompress(bytes.fromhex(b["panel"][0]["labels"]))
    out = [tuple(b["groups"][j][0] for j in v[i : i + 6]) for i in range(0, len(v), 6)]
    for depth, x in a["results"].items():
        if (
            sum(w for k, w, j, c, t in x["visits"] if c) != x["paths"]
            or x["paths"] != {"2": 592, "3": 480}[depth]
        ):
            raise ArithmeticError("control")
    if len(out) != 170 or list(out[0]) != b["panel"][0]["example"]:
        raise ArithmeticError("winners")
    return out, a["bases"]


def marks():
    return [v for v in old.histories() if v[3] == 20]


def projected(loops, after):
    loc = {(z, a): j for j, (_, a, z, b, _) in enumerate(loops)}
    cols = [(loc[z, a], loc.get((z, b), -1)) for _, a, z, b, _ in after]
    return lambda v: tuple(v[i] - (v[j] if j >= 0 else 0) for i, j in cols)


def panel(t, data, names, keys):
    k, wt, pair, j, before, a, h, t0, v = t
    red = old.project(before)
    pool = {}
    for i in range(len(names)):
        if i in pair or i == j:
            continue
        new = route.rebase(old.N, names, [*pair, i])
        z = old.projection(before, new)[0] if len(new) != len(before) else 0
        q = red(old.unpack(z, len(before)))
        # Every odd multiple spans precisely the same cyclic module.
        qr = min(tuple((u * s) % 8 for u in q) for s in (1, 3, 5, 7))
        pool.setdefault(qr, []).append(i)
    groups = list(data[0])
    args = [f"{data[2]} {len(pool)} {len(groups)} {len(keys)}"]
    for row, indices in pool.items():
        args.append(" ".join(map(str, [len(indices), *indices, *bits(row)])))
    args.append(" ".join(map(str, bits(v))))
    args.extend(textrows(g) for g in groups)
    args.extend(" ".join(map(str, r)) for r in keys)
    return "\n".join(args) + "\n", pool


def names_():
    return get("digits", old.old.XII)[str(old.N)]["components"]


def data_():
    return old.old.quotient(*next(old.old.controls()))


def chart(t, names, extra):
    loops = route.rebase(old.N, names, [*t[2], t[3], *extra])
    carry = projected(t[5], loops)
    return loops, u.parity(carry(old.unpack(t[6], len(t[5]))))


def verify(exe, t, names, bases, keys, answer):
    # Literal signed observations on the rebased loops. Independent of
    # the 21-coordinate module calculation and of grouping by a generator.
    indices = sorted(set(chain.from_iterable(keys)))
    inverse = {j: i for i, j in enumerate(indices)}
    args = [f"{len(answer)} {len(keys)} {len(indices)}"]
    args.extend(" ".join(str(inverse[k]) for k in key) for key in keys)
    for j in answer:
        l, h = chart(t, names, [j])
        args.extend([str(h), textrows([r for b in u.BASES for r in u.observe(l, b)])])
        args.extend(textrows(u.observe(l, bases[i])) for i in indices)
    raw = check_output([exe], input="\n".join(args) + "\n", text=True)
    if [v.split() for v in raw.splitlines()] != list(answer.values()):
        raise ArithmeticError("literal")


def classify(s):
    if s == "3444444":
        return "strict"
    if int(s[0]) < 3:
        return "earlier"
    if "4" * 6 != s[1:]:
        return "shorter"
    raise ArithmeticError(s)


def check_path(t, names, bases, key, options, greedy):
    taken = []
    traces = []
    for i in options:
        l, h = chart(t, names, [*taken, i])
        code = "".join(map(str, old.replay(l, h, key, bases)[1]))
        traces.append([i, len(l), code])
        if classify(code) == "strict":
            taken.append(i)
        elif not greedy:
            raise ArithmeticError("failed")
    return [taken, traces]


def solve(exe, other, t, names, bases, keys, data):
    inp, pool = panel(t, data, names, keys)
    raw = check_output([exe], input=inp, text=True).splitlines()
    values = [s.split() for s in raw[:-4]]
    costs = list(map(int, raw[-3].split()))
    count = int(raw[-2])
    longest = list(map(int, raw[-1].split()))
    answer = dict(sorted((j, list(v)) for s, v in zip(pool.values(), zip(*values)) for j in s))
    verify(other, t, names, bases, keys, answer)
    first = [r[0] for r in answer.values()]
    stats = list(map(lambda row: dict(Counter(map(classify, row))), zip(*answer.values())))
    ineffective = [i for i in answer if len(chart(t, names, [i])[0]) == len(t[5])]
    greedy = check_path(t, names, bases, keys[0], answer, True)
    check = check_path(t, names, bases, keys[0], longest, False)
    path_data = list(map(int, raw[-4].split()))
    paths = [path_data[i : i + len(longest)] for i in range(0, len(path_data), len(longest))]
    if len(paths) != count or len(set(map(tuple, paths))) != count or paths[0] != longest:
        raise ArithmeticError("ties")
    effective = []
    for path in paths:
        l, h = chart(t, names, path)
        if old.replay(l, h, keys[0], bases)[1] != [3] + [4] * 6:
            raise ArithmeticError("maximum")
        effective.append(len(t[5]) - len(l))
    payload = bytes(int(c) for s in answer.values() for word in s for c in word)
    return dict(
        id=t[0],
        pair=t[2],
        visits=t[1],
        directions=list(pool.values()),
        no_loss=ineffective,
        second=list(answer),
        codes=compress(payload, 9).hex(),
        checks=len(payload),
        first=dict(Counter(first)),
        stats=stats,
        greedy=greedy,
        maximum=check,
        maximum_count=count,
        maxima=paths,
        effective=effective,
        work=costs,
    )


def run(times, inputs):
    started = perf_counter()
    keys, bases = words()
    data = data_()
    names = names_()
    with TemporaryDirectory() as d:
        exe, other = (build(d, name, Path(__file__).parent) for name in ("digits", "digit_verify"))
        times["setup"] = perf_counter() - started
        rows = []
        for t in marks():
            started = perf_counter()
            rows.append(solve(exe, other, t, names, bases, keys, data))
            times[str(t[0])] = perf_counter() - started
    return dict(keys=keys, labels=[bases[i] for i in keys[0]], visits=[592, 480], rows=rows)

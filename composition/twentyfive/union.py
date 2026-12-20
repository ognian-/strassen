"""Insertion-only repair policies, exact ideal machines and controls."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from zlib import compress, decompress

from ..campaign24 import ARCHIVE
from ..nine.matrix import build
from ..twentyfour import union as old
from ..twentyfour.wires import x
from .harmonics import (
    arguments,
    bits,
    buildwire,
    collapse,
    expansion,
    partition,
    price_terms,
    shadows,
)


def encode(values):
    return compress(b"".join(v.to_bytes(2, "little") for v in values), 9).hex()


def decode(blob):
    raw = decompress(bytes.fromhex(blob))
    return [int.from_bytes(raw[i : i + 2], "little") for i in range(0, len(raw), 2)]


def read(machine):
    top = decode(machine["top"])
    stream = iter(decode(machine["policy"]))
    answers = {}
    states = 0
    for m, r in enumerate(top):
        if r != m:
            continue
        y = next(stream) + 65536 * next(stream)
        groups = [next(stream) for i in range(next(stream))]
        if sum(groups) != 4095 or sum(t.bit_count() for t in groups) != 12:
            raise ArithmeticError("partition")
        codes = {}
        for g in groups:
            votes = {y >> (i * 2) & 3 for i in bits(g)}
            if len(votes) != 1:
                raise ArithmeticError("not a choice")
            for i in bits(g):
                codes[i] = (states, next(iter(votes)))
            states += 1
        answers[m] = codes
    if next(stream, None) is not None or len(top) != 16384 or states != machine["upper"]:
        raise ArithmeticError("archive")
    return top, answers


def parse(raw, prior):
    rows = []
    for line in raw.splitlines():
        label, *rest = line.split()
        values = list(map(int, rest))
        if label == "bound":
            lower, edges, n, *clique = values
            if len(clique) != 2 * n or sum(clique[1::2]) != lower:
                raise ArithmeticError("clique")
        elif label == "extra":
            fixed = dict(zip(clique[::2], clique[1::2]))
            extra = [values[i : i + 3] for i in range(0, len(values), 3)]
            initial = lower
            lower += sum(b.bit_count() - fixed[u] for u, v, b in extra)
        elif label == "trial":
            trials = [values[j : j + 4] for j in range(0, len(values), 4)]
        elif label == "policy":
            upper, conditional, method, *top = values
        elif label == "choices":
            controls = prior["menus"][len(rows)]
            base = [controls["ties"][0], controls["left"][0], controls["common"]["upper"]]
            if lower > upper or upper > min(base) or trials[method // 2][method % 2] != upper:
                raise ArithmeticError("bounds")
            it = iter(values)
            words = []
            for y in it:
                k = next(it)
                words.extend([y % 65536, y // 65536, k])
                words.extend(next(it) for i in range(k))
            record = dict(
                lower=lower,
                initial=initial,
                extra=extra,
                edges=edges,
                n=n,
                clique=encode(clique),
                trials=trials,
                upper=upper,
                conditional=conditional,
                method=method,
                top=encode(top),
                policy=encode(words),
                base=base,
            )
            read(record)
            rows.append(record)
        else:
            raise ArithmeticError("stream")
    if len(rows) != 24:
        raise ArithmeticError("menu count")
    return rows


def machine(masks, add, clear, direct, alias, width):
    n = len(masks)
    mode = list(range(n))
    transitions = [e + [t + n for t in e] for e in add + clear] + [
        mode + mode,
        [t + n for t in mode + mode],
    ]
    outputs = [
        (p, delta, (u, v), m)
        for (p, delta, u, v), m in zip(direct + alias, masks + [collapse(m, width) for m in masks])
    ]
    results = []
    for edits in [False, True]:
        links = transitions if edits else transitions[: len(add)] + transitions[-2:]
        histories = []
        for column in zip(*outputs):
            colors, count = partition(column)
            sizes = [count]
            while True:
                classes, k = partition(
                    (c, *(colors[e[i]] for e in links)) for i, c in enumerate(colors)
                )
                if classes == colors:
                    break
                if k <= sizes[-1]:
                    raise ArithmeticError("refinement")
                sizes.append(k)
                colors = classes
            histories.append([sizes, encode(colors)])
        results.append(histories)
    return dict(order=len(masks), alphabet=[len(add), len(clear)], counts=results)


def six():
    # The first six-free instance communicated during XXV. Restrict
    # edits to singleton insertions and clears, plus one fixed doubleton.
    fixed = [4, 6, 11, 18, 19, 22, 32, 36, 36, 36, 36]
    types = [(c, min(c, 26), 0, 1) for c in fixed] + [(18, 17, k, 1) for k in (1, 2, 9, 9, 9, 9)]
    cells = {
        sum(v << j for j, v in enumerate(m[-6:])): (sum(q), sum(q[:18]))
        for m, q in x.w.layer_data(types).items()
    }
    low, high = shadows(6)
    star = 1 + sum(1 << (1 << j) for j in range(6))

    def masksum(m):
        return price_terms([cells[i] for i in bits(m)])

    def verify(m):
        d = masksum(m)
        a = expansion(m, high)
        q = [sum(masksum(low[i])[j] * v for i, v in a.items()) for j in range(1, 4)]
        if q != list(d[1:]):
            raise ArithmeticError("expansion")
        return d

    out = []
    for edge in [0] + [i for i in range(64) if i.bit_count() == 2]:
        inputs = [1 << i for i in range(6)] + ([edge] if edge else [])
        masks = sorted(
            {1 + sum(1 << (1 << j) for j in bits(u)) for u in range(64)}
            | {(1 + sum(1 << (1 << j) for j in bits(u))) | low[edge] for u in range(64)}
        )
        loc = {m: j for j, m in enumerate(masks)}
        add = [[loc[m | low[i]] for m in masks] for i in inputs]
        clear = [[loc[m & ~high[i]] for m in masks] for i in inputs]
        direct = list(map(verify, masks))
        alias = [verify(collapse(m, 6)) for m in masks]
        trial = machine(masks, add, clear, direct, alias, 6)
        out.append(
            [
                edge,
                verify(star | low[edge]),
                [m for m, q in zip(masks, direct) if q[0] == 3],
                [m for m, q in zip(masks, alias) if q[0] == 3],
                trial,
            ]
        )
    if out[0][2] != [star]:
        raise ArithmeticError("six")
    return dict(star=star, cells=[cells[i] for i in range(64)], trials=out)


def run(times, inputs):
    started = perf_counter()
    prior = old.run({}, ARCHIVE)
    if json.loads(json.dumps(prior)) != json.loads((ARCHIVE / "union.json").read_text()):
        raise ArithmeticError("clear control")
    times["controls"] = perf_counter() - started
    started = perf_counter()
    a, args = arguments()
    with TemporaryDirectory(prefix="xxv-digits-") as tmp:
        rows = parse(
            check_output([build(tmp, "union", Path(__file__).parent)], input=args, text=True), prior
        )
    times["machines"] = perf_counter() - started
    started = perf_counter()
    masks, add, clear, direct, alias, union = buildwire(
        json.loads((ARCHIVE / "wires.json").read_text())["replay"][0]
    )
    five = machine(masks, add, clear, direct, alias, 5)
    trial = six()
    times["ideals"] = perf_counter() - started
    return dict(controls=prior["star"], rows=rows, five=five, six=trial)

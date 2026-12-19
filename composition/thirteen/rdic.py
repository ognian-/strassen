"""Small row libraries and the distinction between two kinds of diagonal zero."""

import json
from itertools import product
from random import Random
from time import perf_counter
from statistics import median
from ..campaign12 import ARCHIVE
from ..twelve import union as u
from ..geometry import basis, indices

EXTRA = (17, 19, 21, 22, 23, 24, 26, 27, 28, 30, 32, 36)


def outside(span, v):
    return len(basis(span + [v])) > len(span)


def small(rows, width, level, separate):
    def passes(keys):
        flags = u.flags(u.reduce_flags([rows[k] for k in keys], depth=level))
        return len(basis(separate + flags[-1])) > len(separate)

    def prune(order):
        live = list(rows)
        for k in order:
            sub = [i for i in live if i != k]
            if passes(sub):
                live = sub
        return live

    keys = min((prune(order) for order in (list(rows), list(reversed(rows)))), key=len)
    if not passes(keys) or any(passes([i for i in keys if i != k]) for k in keys):
        raise ArithmeticError("not minimal")
    _, w = u.layers([rows[i] for i in keys], width, level)
    cert = next(v for v in w if outside(separate, v["functional"]))
    return dict(rows=keys, dual=cert["dual"], functional=cert["functional"], arrival=cert["k"])


def run(times, inputs):
    panel = json.loads((ARCHIVE / "rdic.json").read_text())
    out = []
    for r in u.charts():
        n = r["centre"]
        jobs = [
            (d, m)
            for d in panel[str(n)]["configurations"]
            for m in d["minimal"]
            if m.bit_count() == 4
        ]
        if not jobs:
            continue
        obs = {b: u.observe(r["loops"], b) for b in (*u.BASES, *u.EXTRA, *EXTRA)}
        cache = {}

        def single(b, drop, level):
            key = b, drop if drop and drop[0] == b else None
            if key not in cache:
                cache[key] = u.flags(
                    u.reduce_flags([v for j, v in enumerate(obs[b]) if (b, j) != drop])
                )
            return cache[key][level - 1]

        grouped = {}
        for d, m in jobs:
            tag = d["extra"], d["k"]
            grouped.setdefault(tag, []).append(m)
        for (extra, level), supports in grouped.items():
            axes = (*u.BASES, extra)
            library = []
            start = perf_counter()
            for m in supports:
                src = [axes[j] for j in indices(m)]
                rows = {(b, j): v for b in src for j, v in enumerate(obs[b])}
                sep = basis(sum((single(b, None, level) for b in src), []))
                cert = small(rows, len(r["loops"]), level, sep)
                if set(src) != {k[0] for k in cert["rows"]}:
                    raise ArithmeticError("minimal support")
                library.append(dict(support=m, **cert))
            setup = perf_counter() - start
            queries = []
            # Restrict to masks of size >=4 with the new chart and no
            # smaller known conflict. Perturb observations AFTER fitting.
            d = next(
                a for a in panel[str(n)]["configurations"] if (a["extra"], a["k"]) == (extra, level)
            )
            cases = []
            start = perf_counter()
            for m in range(64, 128):
                if m.bit_count() < 4 or any(h.bit_count() < 4 and h & m == h for h in d["minimal"]):
                    continue
                bases = [axes[j] for j in indices(m)]
                source = {(b, j): v for b in bases for j, v in enumerate(obs[b])}
                for drop, add in (
                    [(None, None)] + [(k, None) for k in source] + [(None, b) for b in EXTRA]
                ):
                    sep = basis(
                        sum((single(b, drop, level) for b in bases + ([add] if add else [])), [])
                    )
                    joint = [v for k, v in source.items() if k != drop] + (obs[add] if add else [])
                    z = u.flags(u.reduce_flags(joint, depth=level))[-1]
                    if len(basis(sep + z)) != len(z):
                        raise ArithmeticError("containment")
                    queries.append((m, drop, sep))
                    cases.append([m, drop, add, len(z) - len(sep)])
            direct = perf_counter() - start
            trials = []
            elapsed = []
            for j in range(len(library) + 1):
                runs = []
                for _ in range(5):
                    start = perf_counter()
                    predicted = [
                        any(
                            c["support"] & m == c["support"]
                            and drop not in c["rows"]
                            and outside(sep, c["functional"])
                            for c in library[:j]
                        )
                        for m, drop, sep in queries
                    ]
                    runs.append(perf_counter() - start)
                if any(v and not w[-1] for v, w in zip(predicted, cases)):
                    raise ArithmeticError("false positive")
                elapsed.append(median(runs))
                trials.append(sum(predicted))
            times[f"{n}-{extra}-{level}"] = dict(fit=setup, queries=direct, prefix=elapsed)
            out.append(
                dict(
                    centre=n,
                    extra=extra,
                    level=level,
                    library=library,
                    hits=trials,
                    cases=[row + [v] for row, v in zip(cases, predicted)],
                )
            )
    return out


def naive(maps, width):
    # Independent exhaustive enumeration of all lifts modulo four.
    separate = [set() for _ in maps]
    joint = [set() for _ in range(1 << len(maps))]
    for v in product(range(4), repeat=width):
        parity = sum((a % 2) << i for i, a in enumerate(v))
        good = 0
        for i, rows in enumerate(maps):
            if all(sum(x * y for x, y in zip(row, v)) % 4 == 0 for row in rows):
                separate[i].add(parity)
                good |= 1 << i
        sub = good
        while sub:
            joint[sub].add(parity)
            sub = (sub - 1) & good
    return dict(
        intersections=[0]
        + [len(set.intersection(*(separate[i] for i in indices(m)))) for m in range(1, len(joint))],
        common=list(map(len, joint)),
    )


def synthetic():
    rng = Random(1319)
    for trial in range(5000):
        width = 4
        maps = [
            [[rng.randrange(4) for j in range(width)] for _ in range(rng.choice((1, 1, 2)))]
            for i in range(4)
        ]
        table = [[]] + [
            u.flags(u.reduce_flags(sum((maps[i] for i in indices(m)), []), depth=2))[-1]
            for m in range(1, 16)
        ]
        if any(
            len(basis(table[1 << i] + table[1 << j])) == len(table[1 << i])
            for i in range(4)
            for j in range(4)
            if j != i
        ):
            continue
        counts = u.detail([table[1 << i] for i in range(4)], table, width)
        if counts["overcount"][-1] or counts["intersections"] == counts["common"]:
            continue
        d = u.diagnose(counts)
        if "1" in d["factors"].values():
            continue
        actual = naive(maps, width)
        if any(actual[k] != counts[k] for k in actual):
            raise ArithmeticError("independent lift")
        return dict(trial=trial, maps=maps, counts=counts, certificate=d)
    raise ArithmeticError("missing diagonal example")


def union(times, inputs):
    panel = json.loads((ARCHIVE / "rdic.json").read_text())
    out = []
    for r in u.charts():
        n = r["centre"]
        start = perf_counter()
        flags = {b: u.flags(u.reduce_flags(u.observe(r["loops"], b))) for b in (*u.BASES, *u.EXTRA)}
        for extra in u.EXTRA:
            for k in (2, 3):
                single = [flags[b][k - 1] for b in (*u.BASES, extra)]
                # Remove contained parity kernels. Equal kernels retain the first ID.
                keep = sum(
                    1 << i
                    for i, p in enumerate(single)
                    if not any(
                        (len(q) < len(p) or (len(q) == len(p) and j < i))
                        and len(basis(p + q)) == len(p)
                        for j, q in enumerate(single)
                    )
                )

                def intersection(m):
                    return 1 << (
                        len(r["loops"]) - len(basis(sum((single[i] for i in indices(m)), [])))
                    )

                raw = [0] + [intersection(m) for m in range(1, 128)]

                def price(mask):
                    return sum(
                        (-1) ** (m.bit_count() + 1) * raw[m] for m in range(1, 128) if mask & m == m
                    )

                if price(keep) != price(127):
                    raise ArithmeticError("pruning")
                q = next(
                    (
                        v
                        for v in panel[str(n)]["configurations"]
                        if (v["extra"], v["k"]) == (extra, k)
                    ),
                    None,
                )
                gaps = [0] * 128
                if q:
                    for m0, v in q["residual"].items():
                        gaps[int(m0)] = v
                    for i, factor in q["factors"].items():
                        bit = 1 << int(i)
                        for m in range(128):
                            if not m & bit:
                                gaps[m | bit] = int(gaps[m] * u.Fraction(factor))
                    if u.polynomial(gaps) != q["diagonal"]:
                        raise ArithmeticError("labelled factors")
                error = u.zeta(u.coefficients(gaps))
                if error[127] != (q["full"] if q else 0):
                    raise ArithmeticError("XII full diagonal")
                active = [
                    j for j in range(7) if any(gaps[m] != gaps[m ^ (1 << j)] for m in range(128))
                ]
                out.append(
                    dict(
                        centre=n,
                        extra=extra,
                        k=k,
                        conflict=bool(q),
                        full_error=error[127],
                        keep=keep,
                        cost=(1 << keep.bit_count()) - 1,
                        answer=price(keep),
                        substitution_error=error[keep],
                        active=active,
                    )
                )
        times[n] = perf_counter() - start
    return dict(rows=out, diagonal=synthetic())

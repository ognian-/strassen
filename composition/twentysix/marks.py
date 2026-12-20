"""One incompatible jet digit in the two-toggle signed replacement task."""

import json
from collections import Counter
from itertools import combinations
from time import perf_counter

from ..geometry import indices
from ..twentyfive import marks as prior
from ..twentyfive import witness
from .common import get


def collect():
    ref = get("marks")["optimizer"]
    raw = get("marks", prior.PRIOR)["cases"]
    probes = [(tuple(tuple(x) for x in t), n) for (t, n), v in ref["complete"]["rows"]]
    groups = []
    conflicts = Counter()
    for r in raw:
        for i, panel in enumerate(r["panels"]):
            asks = [panel["labels"].index(x) for x in panel["order"]]
            if len(asks) < 6:
                continue
            base, one = prior.old.options(panel, r, r["valid"])
            masks = panel["masks"]
            known = sum(1 << j for j in asks)
            for outside in sorted({v & ~known for v in masks}):
                ids = tuple(j for j, v in enumerate(masks) if v & ~known == outside)
                M = tuple(sum(((masks[j] >> a) & 1) << i for i, a in enumerate(asks)) for j in ids)
                letters = {}
                for x in range(6):
                    for y in range(6):
                        first = base ^ (1 << asks[x])
                        last = first ^ (1 << asks[y])
                        letters[x, y] = tuple(
                            tuple(one(masks[j] & t)[0] for t in (first, last)) for j in ids
                        )
                for k, ((x, y), weight) in enumerate(probes):
                    trial = []
                    for m, (a, b) in enumerate(zip(letters[x], letters[y])):
                        for d, ((p, f, u), (q, g, v)) in enumerate(zip(a, b)):
                            assert f & g
                            if p == q and not u & v:
                                trial.append((ids[m], d))
                    if not trial:
                        continue
                    conflicts[k] += len(trial)
                    groups.append(
                        (r, i, outside, ids, M, asks, k, x, y, letters[x], letters[y], trial)
                    )
    for k, (t, (a, b, v)) in enumerate(ref["complete"]["rows"]):
        assert conflicts[k] == a - b
    assert sum(conflicts.values()) == 2201
    return groups


def emitted():
    rows = get("witness", prior.ARCHIVE)
    out = {}
    for r in rows["logs"]:
        a, b, j = r["a"], r["b"], r["j"]
        if a % 2 or (a - b) % 4:
            continue
        L, R = [[v // r["content"] for v in r[k]] for k in ("left", "right")]
        T = witness.tower(a, b, j, 1)
        for x, y in combinations(T, 2):
            if T[x] == T[y]:
                continue
            if any((u * (x[0] - y[0]) + v * (x[1] - y[1])) % 6 for u, v in zip(L, R)):
                continue
            assert T[x][0] == T[y][0] and (T[x][1] - T[y][1]) % 2
            q = T[x][1] % 2
            out.setdefault((x, y), {}).setdefault(q, [a, b, j, T[x][:2], T[y][:2]])
    return out


def tasks():
    records = collect()
    values = emitted()
    assert len(values) == 63
    repeats = {}
    jobs = []
    signs = {}
    selected = []
    for r, i, outside, ids, M, asks, number, x, y, a, b, trial in records:
        digit = 1 << len(asks)
        for q, proof in sorted(values[x, y].items()):
            # Normalize states by the actual observed coefficient parity.
            pair = (b, a) if q else (a, b)
            states = tuple([*M, *(m + digit for m in M)])
            task = []
            for deadline in range(2):
                block = [(p, u, u) for X in pair for z in X for p, f, u in [z[deadline]]]
                task.append(prior.blocks(block))
            ends = prior.maximal(a & b for a in task[0] for b in task[1])
            key = states, digit, ends
            if key not in repeats:
                repeats[key] = len(jobs)
                words = [len(states), len(asks) + 1, len(ends), *states]
                for h in ends:
                    words.extend([(h >> k) & ((1 << 64) - 1) for k in (0, 64, 128)])
                jobs.append((states, digit, ends, words))
            selected.append((repeats[key], r, i, outside, ids, x, y, q, proof, trial, pair, number))
            signs[r["t"]] = r
    return selected, jobs, signs


def replay(inputs, word):
    M, digit, ends, _ = inputs
    letters = iter(word)
    leaves = []

    def visit(s, t):
        m = next(letters)
        if not m:
            assert any(s & ~v == 0 for v in ends)
            leaves.append(s)
            return 0, 0, 0, 0
        fresh = bool(t & m)
        choices = Counter()
        for h in indices(s):
            choices[(M[h] & m).bit_count()] |= 1 << h
        assert len(choices) > 1
        sides = [visit(choices[h], m if fresh else t | m) for h in sorted(choices)]
        d, r, k, z = map(max, zip(*sides))
        return 1 + d, r + fresh, k + m.bit_count(), z + int(bool(digit & m))

    stats = visit((1 << len(M)) - 1, 0)
    assert next(letters, None) is None and stats[-1] > 0
    return stats, leaves


def signing(t):
    target = tuple(prior.old.bits(tuple(t["shape"]), t["t"]))
    rows = []
    for i, recipe in enumerate(t["recipes"]):
        s = prior.old.lift(tuple(t["shape"]), recipe, target)
        assert bool(s) == t["valid"][i]
        if s:
            assert prior.old.coefficients(tuple(t["shape"]), s) == target
        rows.append(s)
    return rows


def run(times, inputs):
    begin = perf_counter()
    before = get("marks")
    old = before["optimizer"]
    selected, jobs, raw = tasks()
    source = str(len(jobs)) + "\n" + "\n".join(" ".join(map(str, j[3])) for j in jobs) + "\n"
    times["prepare"] = perf_counter() - begin
    from pathlib import Path
    from subprocess import run as invoke
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as d:
        path = Path(d) / "marks"
        begin = perf_counter()
        invoke(
            ["g++", "-O3", "-std=c++20", str(Path(__file__).with_suffix(".cpp")), "-o", str(path)],
            check=True,
        )
        times["compiler"] = perf_counter() - begin
        begin = perf_counter()
        result = invoke([str(path)], input=source, text=True, capture_output=True, check=True)
        times["search"] = perf_counter() - begin
    begin = perf_counter()
    tables = []
    reports = []
    for job, line in zip(jobs, result.stdout.splitlines(), strict=True):
        words = iter(map(int, line.split()))
        row = []
        leaves = []
        for r in range(3):
            block = []
            parts = []
            for tag in range(3):
                depth = next(words)
                tree = [next(words) for _ in range(next(words))]
                z, v = replay(job, tree)
                assert z[0] == depth and z[1] <= r
                if tag != 1:
                    assert z[-1] == 1
                block.append((z, tree))
                parts.append(v)
            a, b, c = [z[0] for z, w in block]
            assert a - 1 <= b <= c <= a
            row.append(block)
            leaves.append(parts)
        steps, states = next(words), next(words)
        assert next(words, None) is None
        reports.append(
            dict(states=job[0], digit=job[1], ends=job[2], results=row, trials=steps, memo=states)
        )
        tables.append(leaves)
    times["audit"] = perf_counter() - begin
    begin = perf_counter()
    unsupported = []
    for r in get("marks", prior.PRIOR)["cases"]:
        v, s, e, profile = prior.old.local_signs(r)
        assert v == r["valid"]
        for i, (u, f) in enumerate(profile):
            if f is None:
                unsupported.append([r["t"], i, u])
    assert len(unsupported) == 24 and json.loads(json.dumps(unsupported)) == old["rejected"]
    signs = {k: signing(v) for k, v in raw.items()}
    history = []
    marked = set()
    stats = Counter()
    for j, r, menu, outside, ids, x, y, q, proof, trial, pair, number in selected:
        choices = pair[0] + pair[1]
        answer = []
        for reset, parts in enumerate(tables[j]):
            z = [a[0][0] for a in reports[j]["results"][reset]]
            stats[reset, *z] += 1
            for tag, leaves in enumerate(parts):
                out = []
                for group in leaves:
                    reply = []
                    for t in (0, 1):
                        common = -1
                        prices = set()
                        for h in indices(group):
                            p, f, u = choices[h][t]
                            common &= u
                            prices.add(p)
                        assert len(prices) == 1 and common
                        i = next(indices(common))
                        if i == len(r["recipes"]):
                            assert prices == {-1}
                        else:
                            assert signs[r["t"]][i] and prices == {r["cost"][i]}
                        reply.append(i)
                    out.append(reply)
                if reset == 2 and tag == 1:
                    answer = out
        for h, t in trial:
            marked.add((r["t"], menu, outside, number, h, t))
        history.append(
            dict(
                job=j,
                t=r["t"],
                menu=menu,
                outside=outside,
                order=ids,
                digits=[x, y],
                bit=q,
                jet=proof,
                conflicts=trial,
                minimizers=answer,
            )
        )
    assert len(marked) == 2201
    times["signing"] = perf_counter() - begin
    return dict(
        history=history,
        reports=reports,
        signs=sorted(signs.items()),
        failed=unsupported,
        hist=sorted(stats.items()),
        controls=old["counts"],
        events=len(marked),
    )

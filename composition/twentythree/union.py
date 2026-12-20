"""One reversible source edit, minimal continuations and transport of lifted rows."""

import json
from collections import Counter, defaultdict
from functools import cache
from random import Random
from time import perf_counter

from ..campaign22 import ARCHIVE
from ..ten import digits as source
from ..twelve import digits as route
from ..twentytwo import union as prev
from ..twentytwo.union import basis, indices, u

ALL = 255


def projection(before, after):
    # New loops are differences of two old generators at one endpoint.
    cols = {(z, a): j for j, (_, a, z, _, _) in enumerate(before)}
    pairs = [(cols[z, a], cols.get((z, b), -1)) for _, a, z, b, _ in after]
    (omit,) = set(range(len(before))) - {j for j, _ in pairs}
    q = (1 << omit) + sum(1 << j for j, k in pairs if k == omit)

    def carry(v):
        return tuple(v[j] - (v[k] if k >= 0 else 0) for j, k in pairs)

    if any(k not in (-1, omit) for j, k in pairs) or any(
        t % 2 for t in carry([q >> i & 1 for i in range(len(before))])
    ):
        raise ArithmeticError("source map")
    return q, carry


def projected(carry, state):
    # The normalized pivot at level j represents an actual row times 2^j.
    return u.reduce_flags(
        [carry(tuple(t << j for t in v)) for j, g in enumerate(state) for _, v in g]
    )


def contained(s, q):
    return int(len(basis([q, *s])) == len(s))


def acquire(paths, after, axes, ledger, clocks):
    w = len(paths)
    if w != len(after) + 1:
        raise ArithmeticError("single contraction")
    q, carry = projection(paths, after)
    t = perf_counter()
    labels = sorted({b for a in axes for b in a})
    raw = {b: u.observe(paths, b) for b in labels}
    fresh = {b: u.observe(after, b) for b in labels}
    if any(fresh[b] != [v for r in raw[b] if any(v := carry(r))] for b in labels):
        raise ArithmeticError("signed chart")
    clocks["rows"] += perf_counter() - t
    ledger["physical_axes"] += len(labels)
    t = perf_counter()
    before = now = None
    reference = {}
    for ax in axes:
        dims, before = prev.intersections(w, raw, ax, before)
        current, now = prev.intersections(w - 1, fresh, ax, now)
        reference[ax] = dims, current
    ledger["physical_stacks"] += now.cache_info().currsize - 1
    clocks["acquire"] += perf_counter() - t

    @cache
    def forecast(menu):
        if not menu:
            return (0,) * 6
        matrix, s, _ = before(menu)
        joint = u.flags(matrix)
        expected = tuple(len(h) - contained(h, q) for h in s + joint)
        # Exact correction from the old lifted pivots alone. Compare each
        # transported flag to the flag from the freshly observed rows.
        t = perf_counter()
        moved = projected(carry, matrix)
        clocks["transport"] += perf_counter() - t
        actual, sep, _ = now(menu)
        f = u.flags(actual)
        ledger["pivots_moved"] += sum(map(len, matrix))
        ledger["rows_cold"] += sum(len(raw[b]) for b in menu)
        for j, (a, b) in enumerate(zip(u.flags(moved), f, strict=True)):
            if len(a) != len(b) or len(basis(a + b)) != len(b):
                raise ArithmeticError("transport failure")
            if expected[j + 3] > len(b) or expected[j] > len(sep[j]):
                raise ArithmeticError("projection")
            ledger[f"joint_extra_{j + 1}"] += len(b) - expected[j + 3]
            ledger[f"separate_extra_{j + 1}"] += len(sep[j]) - expected[j]
        return expected

    t = perf_counter()
    output = {}
    for ax in axes:
        dims, current = reference[ax]
        predicted = [forecast(tuple(sorted({ax[i] for i in indices(m)}))) for m in range(256)]
        output[ax] = (dims, current, predicted)
    clocks["check_projection"] += perf_counter() - t
    before.cache_clear()
    now.cache_clear()
    forecast.cache_clear()
    return q, output, prev.tiny(fresh, axes[0])


def coefficients(values):
    x = values[::-1]
    for i in range(8):
        for m in range(256):
            if m >> i & 1:
                x[m] -= x[m ^ (1 << i)]
    if u.zeta(x)[::-1] != values:
        raise ArithmeticError("complement")
    return x


def collapse(m):
    return (m & 63) | (64 if m & 192 else 0)


def witness_table(h, repeat, ledger):
    # Exact lists use a mask over signed coefficient addresses.
    active = 0
    z = [0] * 256
    for m, x in enumerate(h):
        if x:
            active |= m
            z[m] = 1 << m
    masks = u.zeta(z)
    if not repeat:
        return active, masks, masks, h
    k = [0] * 128
    for i, x in enumerate(h):
        k[collapse(i)] += x
    if k != h[:128]:
        raise ArithmeticError("duplicate inclusion-exclusion")
    compressed = u.zeta([int(bool(x)) << i for i, x in enumerate(k)])
    compact = [compressed[collapse(i)] for i in range(256)]
    ledger["duplicate_slots"] += 1
    ledger["duplicate_raw_witnesses"] += sum(m.bit_count() for m in masks)
    ledger["duplicate_physical_witnesses"] += sum(m.bit_count() for m in compact)
    ledger["duplicate_diagonal_changes"] += int(diagonal(h) != diagonal(k))
    return active, masks, compact, k


def diagonal(h):
    result = [0] * 9
    for i, x in enumerate(h):
        result[i.bit_count()] += x
    if sum(result) != sum(h):
        raise ArithmeticError("diagonal")
    return result


def compare(width, raw, new, predict, repeat, ledger):
    panel = []
    diagnostics = []
    for d in range(3):
        readings = []
        for w, rank in ((width, raw), (width - 1, new)):
            h, e, a = prev.union_table(w, rank, d)
            active, labels, physical, k = witness_table(h, repeat, ledger)
            readings.append((e, a, h, labels, physical, k, active))
        e, a, h, *_ = readings[0]
        v, b, s, *_ = readings[1]
        est = u.zeta(
            u.coefficients(
                [(1 << (width - 1 - r[d])) - (1 << (width - 1 - r[d + 3])) for r in predict]
            )
        )
        hidden = any(h) and e[-1] == 0
        prefix = f"d{d + 1}_"
        ledger[prefix + "readings"] += 1
        ledger[prefix + "rank_errors"] += sum(
            (p[d], p[d + 3]) != (r[d], r[d + 3]) for p, r in zip(predict, new)
        )
        ledger[prefix + "sign_errors"] += sum(
            (x > 0) - (x < 0) != (y > 0) - (y < 0) for x, y in zip(est, v)
        )
        ledger[prefix + "prediction_errors"] += sum(x != y for x, y in zip(est, v))
        ledger[prefix + "new_visible"] += int(v[-1] != 0 and e[-1] == 0)
        ledger[prefix + "hidden"] += int(hidden)
        ledger[prefix + "revealed"] += int(hidden and v[-1] != 0)
        ledger[prefix + "missed_reveals"] += int(hidden and (est[-1] != 0) != (v[-1] != 0))
        ledger[prefix + "diagonal_cancellations"] += int(any(s) and not any(diagonal(s)))
        ledger[prefix + "changed_diagonals"] += int(diagonal(h) != diagonal(s))
        ledger[prefix + "edited_hidden"] += int(any(s) and not v[-1])
        diagnostics.append(
            [
                int(hidden),
                e[-1],
                est[-1],
                v[-1],
                diagonal(s),
                next((i for i in range(256) if est[i] != v[i]), None),
            ]
        )
        panel.append(readings)
    return panel, diagnostics


def signatures(menu, kind):
    # kind = error, exact count, pair, labelled or collapsed witnesses
    fixed = 0
    touched = set()
    changed = set()
    for readings, repeat in menu:
        if kind in (0, 1, 2):
            for d in (0, 1) if kind == 2 else (kind,):
                x, y = [coefficients(row[d]) for row in readings]
                for i, (a, b) in enumerate(zip(x, y)):
                    if a or b:
                        touched.add(i)
                    if a != b:
                        changed.add(i)
        else:
            d = 2 if kind == 3 else 5
            if readings[0][d] != readings[1][d]:
                changed.add(0)
            for row in readings:
                for i in indices(row[6]):
                    touched.add(192 if kind == 4 and repeat and i >= 6 else 1 << i)
    for i in touched:
        fixed |= i

    def key(m):
        active = 0
        for i in touched:
            if not m & i:
                active |= i
        return active, any(not m & i for i in changed)

    return [key(m) for m in range(256)], fixed, bool(changed)


def answer(pair, kind, source, m):
    row = pair[source]
    if kind < 2:
        return row[kind][m]
    if kind == 2:
        return row[0][m], row[1][m]
    v = row[kind][m]
    k = 2 if kind == 3 else 5
    # Positive and negative labels remain distinct. The corresponding
    # indexed vector supplies exact coefficient values.
    return v, tuple(row[k][j] for j in indices(v))


def machine(menu, kind, clocks):
    t = perf_counter()
    keys, live, distinct = signatures(menu, kind)
    present = [[answer(p, kind, s, m) for p, _ in menu] for s in (0, 1) for m in range(256)]
    clocks["keys"] += perf_counter() - t

    def assemble(clear):
        t = perf_counter()
        code = []
        for s in (0, 1):
            for m, (key, change) in enumerate(keys):
                code.append((m & live, s * distinct) if clear else (key, s * change))
        edges = {}
        values = {}
        for q, k in enumerate(code):
            row = [code[q | 1 << j] for j in range(8)]
            if clear:
                row.extend(code[q & ~(1 << j)] for j in range(8))
            row.extend((code[q & 255], code[q | 256]))
            if edges.setdefault(k, row) != row or values.setdefault(k, present[q]) != present[q]:
                raise ArithmeticError("machine replay")
        clocks["edges"] += perf_counter() - t
        # Independently minimize by refining equal present answers until
        # all future words agree. Checking every original edge above proves
        # sufficiency. Trivial final blocks prove necessity.
        t = perf_counter()
        groups = {}
        block = {k: groups.setdefault(tuple(v), len(groups)) for k, v in values.items()}
        while True:
            refined = {}
            nxt = {}
            for k, states in edges.items():
                key = (block[k], *(block[z] for z in states))
                nxt[k] = refined.setdefault(key, len(refined))
            if len(groups) == len(refined):
                break
            block, groups = nxt, refined
        if len(groups) != len(edges):
            raise ArithmeticError("nonminimal machine")
        clocks["minimize"] += perf_counter() - t
        return code, edges, values

    return assemble(False), assemble(True)


def replay(i, controls, menu, ledger, clocks):
    requests = Random(22080 + i).sample(range(256), 256)
    for clear, (code, edges, values) in enumerate(controls):
        state = code[0]
        last = steps = resets = 0
        t = perf_counter()
        out = []
        for j, m in enumerate(requests):
            if not clear and last & ~m:
                state = code[0]
                last = 0
                resets += 1
            for b in indices(last & ~m):
                state = edges[state][8 + b]
            for b in indices(m & ~last):
                state = edges[state][b]
            steps += (last ^ m).bit_count()
            last = m
            for s, edit in ((0, None), (1, -1), (0, -2)):
                if edit is not None:
                    state = edges[state][edit]
                if state != code[m + 256 * s]:
                    raise ArithmeticError("source edit")
                out.append(values[state][j % 27])
        clocks["decode"] += perf_counter() - t
        if out != [menu[j % 27][0][s][0][m] for j, m in enumerate(requests) for s in (0, 1, 0)]:
            raise ArithmeticError("stream")
        prefix = "clear_" if clear else "insert_"
        ledger[prefix + "slot_edits"] += steps
        ledger[prefix + "source_sets"] += 2 * len(requests)
        ledger[prefix + "resets"] += resets
        ledger[prefix + "queries"] += len(out)


def run(times, inputs):
    panel = json.loads((ARCHIVE / "union.json").read_text())
    cases = panel["cases"]
    paths = {c["centre"]: c["loops"] for c in u.charts()}
    graphs = source.extract(json.loads((source.NINE / "geometry.json").read_text())["full"])
    ledger = Counter()
    clocks = Counter()
    jobs = defaultdict(list)
    for i, (c, w, extra, *_) in enumerate(cases):
        jobs[c].append(i)
    tables = {}
    edited = []
    centres = []
    for c, ids in jobs.items():
        labels = [(*u.BASES, *cases[i][2]) for i in ids]
        names = route.routes(c, graphs[c])
        before = route.rebase(c, names, [])
        if paths[c] != before:
            raise ArithmeticError("graph")
        after = route.rebase(c, names, [0])
        q, data, tiny = acquire(before, after, labels, ledger, clocks)
        centres.append([c, names[0], q, tiny])
        t = perf_counter()
        for i, ax in zip(ids, labels):
            dims, new, pred = data[ax]
            if bytes(x for r in dims for x in r).hex() != cases[i][3]:
                raise ArithmeticError("reference")
            repeat = ax[-1] == ax[-2]
            results, checks = compare(len(before), dims, new, pred, repeat, ledger)
            tables[i] = [(a, repeat) for a in results]
            edited.append([i, bytes(x for r in new for x in r).hex(), checks])
        clocks["tables"] += perf_counter() - t
    duplicates = []
    for i, readings in tables.items():
        if readings[0][1]:
            sizes = [[len(v[1]) for v in machine(readings, kind, clocks)] for kind in (3, 4)]
            duplicates.append([i, sizes])
    controls = []
    engines = {}
    reports = []
    for i, ids, old, *_ in panel["records"]:
        key = tuple(ids)
        menu = [reading for idx in ids for reading in tables[idx]]
        if key not in engines:
            variants = [machine(menu, kind, clocks) for kind in range(5)]
            sizes = [[len(v[1]) for v in ctrl] for ctrl in variants]
            if any(
                len(set(v[0][:256])) < b
                for v, b in zip((*variants[0], *variants[2]), old, strict=True)
            ):
                raise ArithmeticError("lost old residual")
            engines[key] = (sizes, variants[0])
        sizes, ctrl = engines[key]
        reports.append([i, sizes])
        replay(i, ctrl, menu, ledger, clocks)
    fresh = json.loads((inputs / "faces.json").read_text())["routes"]
    original = next(
        c["loops"]
        for c in json.loads((ARCHIVE / "faces.json").read_text())["complexes"]
        if c["centre"] == fresh["centre"]
    )
    axes = [(*u.BASES, 3, 5), (*u.BASES, 7, 9), (*u.BASES, 3, 3)]
    control = Counter()
    q, data, tiny = acquire(original, fresh["after_loops"], axes, control, clocks)
    for ax in axes:
        _, report = compare(len(original), *data[ax], ax[-1] == ax[-2], control)
        controls.append([ax, report])
    times.update(clocks)
    return dict(
        centres=centres,
        edited=edited,
        clients=reports,
        duplicates=duplicates,
        ledger=ledger,
        control=dict(q=q, checks=controls, tiny=tiny, ledger=control),
    )

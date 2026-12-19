"""Transport dual identities by exact modular corrections on available rows."""

import json
from collections import Counter
from time import perf_counter

from ..campaign13 import ARCHIVE as XIII
from ..campaign14 import ARCHIVE as XIV
from ..fourteen.rdic import HOLD, prev, u
from ..geometry import basis, indices

FRESH = (43, 44, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55)


def study(r, source, loops):
    axes = (*u.BASES, r["base"])
    pool = source["library"] + r["trained"]
    level = r["level"]
    q = 1 << level
    obs = {b: u.observe(loops, b) for b in set((*axes, *prev.EXTRA, *HOLD, *FRESH))}
    # Four bits per residue. A guard bit prevents cross-lane borrows.
    ones = sum(1 << (4 * i) for i in range(len(loops)))
    mask = (q - 1) * ones

    def pack(row):
        return sum((a % q) << (4 * i) for i, a in enumerate(row))

    multiples = {
        (b, i): [pack([z * x for x in v]) for z in range(q)]
        for b, rows in obs.items()
        for i, v in enumerate(rows)
    }
    charts = {}
    evidence = []
    for c in pool:
        ev = [
            (tuple(k), a * 2 ** (level - c["arrival"]) % q)
            for k, a in zip(c["rows"], c["dual"], strict=True)
        ]
        evidence.append(ev)

    def single(b, drop):
        k = (b, drop[1] if drop and drop[0] == b else None)
        if k not in charts:
            rows = {(b, j): v for j, v in enumerate(obs[b]) if j != k[1]}
            charts[k] = rows, u.flags(u.reduce_flags(list(rows.values()), depth=level))[-1]
        return charts[k]

    def trial(m, drop, b, prior):
        parts = [single(k, drop) for k in [axes[i] for i in indices(m)] + [b]]
        rows = {k: v for p, _ in parts for k, v in p.items()}
        span = basis(x for _, g in parts for x in g)
        ids = {v: k for k, v in rows.items()}
        missing = []
        for i, c in enumerate(pool):
            if not prev.outside(span, c["functional"]):
                continue
            ev = [(k, z) for k, z in evidence[i] if obs[k[0]][k[1]] not in ids]
            if not ev:
                if prior is not None and prior[1] is None:
                    raise ArithmeticError("XIV equality")
                return "same", i, [], None
            missing.append((i, ev))
        if prior is not None and prior[1] is not None:
            raise ArithmeticError("prior")
        if not missing:
            return "miss", None, [], None
        terms = {0: None}
        for k in rows:
            for z in range(1, q):
                terms.setdefault(multiples[k][z], (*k, z))
        best = None
        for i, ev in missing:
            target = 0
            for k, z in ev:
                target = (target + multiples[k][z]) & mask
            if target in terms:
                best = i, [terms[target]] if target else []
                break
            if best:
                continue
            for a, left in terms.items():
                right = terms.get((target + q * ones - a) & mask)
                if right is not None:
                    best = i, [left, right]
                    break
        if not best:
            return "miss", None, [], None
        i, repair = best
        kept = [(*ids[obs[k[0]][k[1]]], z) for k, z in evidence[i] if obs[k[0]][k[1]] in ids]
        actual = [
            sum(z * rows[k, j][t] for k, j, z in kept + repair) % q for t in range(len(loops))
        ]
        if (
            any(v % (q // 2) for v in actual)
            or u.parity(x // (q // 2) for x in actual) != pool[i]["functional"]
        ):
            raise ArithmeticError("modular repair")
        return str(len(repair)), i, repair, kept

    out = []

    def extension(m, drop, b):
        parts = [single(k, drop) for k in [axes[i] for i in indices(m)] + [b]]
        rows = {k: v for p, _ in parts for k, v in p.items()}
        span = basis(x for _, g in parts for x in g)
        levels, proof = u.layers(list(rows.values()), len(loops), depth=level)
        joint = levels[-1]
        previous = basis(span)
        lib = [c["functional"] for c in pool]
        # Find a library vector or a sum of them landing in the joint
        # flag outside the separate span. Track the combination itself.
        piv = {}
        candidates = []

        def reduce(v, code):
            while v:
                if v.bit_length() not in piv:
                    break
                w, index = piv[v.bit_length()]
                v ^= w
                code ^= index
            return v, code

        for v in joint:
            z, _ = reduce(v, 0)
            if z:
                piv[z.bit_length()] = (z, 0)
        for i, v in enumerate(lib):
            if prev.outside(previous, v) and not prev.outside(joint, v):
                candidates.append((1 << i, v))
            z, code = reduce(v, 1 << i)
            if z:
                piv[z.bit_length()] = (z, code)
            else:
                value = 0
                for j in indices(code):
                    value ^= lib[j]
                if prev.outside(previous, value):
                    candidates.append((code, value))
        if not candidates:
            return None
        code, target = min(candidates, key=lambda r: r[0].bit_count())
        piv.clear()
        vecs = [(u.parity(v), {i: q // 2}) for i, v in enumerate(rows.values())]
        vecs.extend(
            (c["functional"], {i: z * 2 ** (level - c["k"]) for i, z in enumerate(c["dual"]) if z})
            for c in proof
        )
        for i, (v, _) in enumerate(vecs):
            z, a = reduce(v, 1 << i)
            if z:
                piv[z.bit_length()] = (z, a)
        rem, ix = reduce(target, 0)
        if rem:
            raise ArithmeticError("flag basis")
        coeff = Counter()
        for j in indices(ix):
            coeff.update(vecs[j][1])
        terms = [(*key, coeff[i] % q) for i, key in enumerate(rows) if coeff[i] % q]
        if any(
            sum(rows[k, j][t] * z for k, j, z in terms) % q != ((target >> t) & 1) * q // 2
            for t in range(len(loops))
        ):
            raise ArithmeticError("combination")
        return [code, target, terms]

    for tag in ("XIV", "fresh"):
        totals = Counter()
        hits = []
        example = {}
        perbase = Counter()
        for m, b, drop, gap, key, old in r["cases"]:
            if tag == "fresh":
                b = FRESH[HOLD.index(b)]
                parts = [single(k, drop) for k in [axes[i] for i in indices(m)] + [b]]
                separate = basis(x for _, g in parts for x in g)
                joint = u.flags(
                    u.reduce_flags([v for p, _ in parts for v in p.values()], depth=level)
                )[-1]
                gap = len(joint) - len(separate)
            totals["queries"] += 1
            if gap:
                totals["truth"] += 1
            method, i, fix, kept = trial(m, drop, b, (key, old) if tag == "XIV" else None)
            totals[method] += 1
            if method != "miss" and not gap:
                raise ArithmeticError("false positive")
            if method not in ("miss", "same"):
                hits.append([m, b, drop, i, fix])
                example.setdefault(method, kept)
            if method == "miss" and gap:
                witness = extension(m, drop, b)
                if witness:
                    code, target, terms = witness
                    mode = "single" if code.bit_count() == 1 else "sum"
                    totals[mode] += 1
                    hits.append([m, b, drop, mode, witness])
                else:
                    perbase[b] += 1
        out.append(dict(split=tag, totals=totals, repairs=hits, examples=example, missed=perbase))
    return dict(centre=r["centre"], level=level, groups=out)


def run(times, inputs):
    panel = json.loads((XIV / "rdic.json").read_text())
    source = json.loads((XIII / "rdic.json").read_text())
    loops = {c["centre"]: c["loops"] for c in u.charts()}
    if set(FRESH) & set((*u.BASES, *HOLD, *prev.EXTRA, *u.EXTRA)):
        raise ArithmeticError("split")
    out = []
    for j, (r, q) in enumerate(zip(panel, source, strict=True)):
        if r["centre"] != q["centre"] or r["level"] != q["level"]:
            raise ArithmeticError("order")
        start = perf_counter()
        out.append(study(r, q, loops[r["centre"]]))
        times[j] = perf_counter() - start
    return out


def decision(tables, width):
    # For each set of remaining coordinates, all distinct cofactors
    # occur regardless of the order of the already assigned coordinates.
    full = (1 << width) - 1

    def split(t, i):
        return tuple(v for j, v in enumerate(t) if not j >> i & 1), tuple(
            v for j, v in enumerate(t) if j >> i & 1
        )

    cof = {full: set(tables)}
    for m in range(full - 1, -1, -1):
        parent = m | ((full ^ m) & -(full ^ m))
        i = (parent ^ m).bit_length() - 1
        cof[m] = {w for v in cof[parent] for w in split(v, (m & ((1 << i) - 1)).bit_count())}
    dp = [(0, ())]
    for m in range(1, full + 1):
        best = []
        for j, i in enumerate(indices(m)):
            count = sum(a != b for v in cof[m] for a, b in [split(v, j)])
            n, order = dp[m ^ (1 << i)]
            best.append((n + count, (i, *order)))
        dp.append(min(best))

    def build(order):
        nodes = {}
        leaves = {}
        cache = {}

        def visit(t, k):
            if k == width:
                return leaves.setdefault(t[0], -1 - len(leaves))
            if (t, k) in cache:
                return cache[t, k]
            j = sum(i < order[k] for i in order[k + 1 :])
            a, b = (visit(q, k + 1) for q in split(t, j))
            ans = a if a == b else nodes.setdefault((order[k], a, b), len(nodes))
            cache[t, k] = ans
            return ans

        roots = [visit(t, 0) for t in tables]
        return dict(order=order, nodes=list(nodes), values=list(leaves), roots=roots)

    n, order = dp[-1]
    dag = build(order)
    if len(dag["nodes"]) != n:
        raise ArithmeticError("order")
    for root, t in zip(dag["roots"], tables):
        for m, v in enumerate(t):
            k = root
            while k >= 0:
                i, a, b = dag["nodes"][k]
                k = b if m >> i & 1 else a
            if dag["values"][-k - 1] != v:
                raise ArithmeticError("DAG")
    return dict(natural=len(build(tuple(range(width)))["nodes"]), **dag)


def union(times, inputs):
    result = []
    errors = []
    for c in u.charts():
        t = perf_counter()
        loops = c["loops"]
        obs = {b: u.observe(loops, b) for b in (*u.BASES, *HOLD, *FRESH)}
        first = [
            u.reduce_flags([r for j in indices(m) for r in obs[u.BASES[j]]]) for m in range(64)
        ]
        for a, b in zip(HOLD, FRESH, strict=True):
            table = first + [u.reduce_flags(obs[a], v) for v in first]
            table += [u.reduce_flags(obs[b], v) for v in table]
            for k, level in enumerate(zip(*(u.flags(v) for v in table)), 1):
                if k == 1:
                    continue
                q = u.detail([level[1 << i] for i in range(8)], level, len(loops))
                gaps = [a - d for a, d in zip(q["intersections"], q["common"])]
                signed = u.coefficients(gaps)
                neutral = sum(
                    1 << j
                    for j in range(8)
                    if all(gaps[i] == gaps[i ^ (1 << j)] for i in range(256))
                )
                terms = [(i, x) for i, x in enumerate(signed) if x and not i & neutral]
                values = tuple(
                    0 if m & neutral else sum(v for i, v in terms if m & i == i) for m in range(256)
                )
                if list(values) != q["overcount"]:
                    raise ArithmeticError("labelled")
                errors.append(values)
                alphabet = max(
                    len({x for m, x in enumerate(values) if m.bit_count() == j}) for j in range(9)
                )
                result.append(
                    dict(
                        centre=c["centre"],
                        extra=[a, b],
                        level=k,
                        neutral=neutral,
                        terms=terms,
                        full=values[-1],
                        nonzero=sum(bool(x) for x in values),
                        alphabet=alphabet,
                    )
                )
        times[c["centre"]] = perf_counter() - t
    return dict(panels=result, dag=decision(errors, 8))

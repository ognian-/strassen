"""Adaptive restoration with a chart header on every physical probe."""

from collections import Counter
from itertools import combinations, product
from pathlib import Path
from subprocess import run as invoke
from tempfile import TemporaryDirectory
from time import perf_counter

from .common import XXIV, get

FULL = (1 << 44) - 1


def physical(keys):
    return [
        sum(1 << j for j, (a, b) in enumerate(keys) if a == base) for base in (2, 4, 8, 10, 12, 16)
    ] + [sum(1 << j for j, (a, b) in enumerate(keys) if b >> i & 1) for i in range(5)]


def fee(block, tests):
    return 1 + block.bit_count() + 3 * sum(bool(m & block) for m in tests[:6])


def meet(items):
    g = 511
    for v in items:
        g &= v
    return g


def states(triple, costs, eps):
    values = []
    for q in range(47):
        if q in triple:
            continue
        row = []
        for i in triple:
            left = [x for x in triple if x != i] + [q]
            for t in left:
                a, b = [j for j in left if j != t]
                row.append(costs[a][b])
        best = min(row)
        values.append(sum(1 << i for i, x in enumerate(row) if x <= best + eps))
    return values


def first(values):
    return [sum(1 << j for j in range(3) if v & (7 << (3 * j))) for v in values]


def replies(values, full):
    if not full:
        return values
    codes = {t: 1 << i for i, t in enumerate(sorted(set(values)))}
    assert max(codes.values()) <= 256
    return [codes[v] for v in values]


def verify(tests, answers, word, limit):
    it = iter(word)

    def visit(S):
        code = next(it)
        if not code:
            assert meet(answers[i] for i in range(44) if S >> i & 1)
            return 0, 0, 0, 0
        i, j = divmod(code - 1, 2)
        a = S & tests[i]
        if j:
            a = S ^ a
        assert a and a != S
        x, y = visit(a), visit(S ^ a)
        return (
            fee(a, tests) + max(x[0], y[0]),
            1 + max(x[1], y[1]),
            max(int(bool(x[1])) + x[2], y[2]),
            a.bit_count() + max(x[3], y[3]),
        )

    z = visit(FULL)
    assert next(it, None) is None and z[2] <= limit
    return z


def encode(tests, i):
    return sum(1 << j for j, t in enumerate(tests) if t >> i & 1)


def admissible(words, panel, radius):
    # A received word must be simultaneously close to every possible source.
    a = words[0] & panel
    for offset in (
        range(1 << len(bin(panel)[2:])) if radius > 1 else (0, *(1 << j for j in range(11)))
    ):
        if offset & ~panel or offset.bit_count() > radius:
            continue
        h = a ^ offset
        if all(((w ^ h) & panel).bit_count() <= radius for w in words):
            return h
    return None


def pilot(inputs, tests):
    controls = get("retention_pilot", inputs)["repairs"]
    bad = [x for x, n, y in controls["obstructions"]]
    original = sorted(set().union(*map(set, bad)))
    assert len(bad) == 10 and all(len(x) == 3 for x in bad)
    assert all(admissible(x, 1, 0) is None and admissible(x, 32, 0) is None for x in bad)
    assert all(admissible(x, 39, 1) is None for x in bad)
    assert all((507 ^ t).bit_count() <= 2 for t in (219, 443, 504))
    assert admissible((0, 3, 5, 6), 7, 1) is None
    samples = []
    for placement in ("prefix", "spread"):
        mapping = {
            x: j if placement == "prefix" else 43 * j // (len(original) - 1)
            for j, x in enumerate(original)
        }
        words = [[encode(tests, mapping[i]) for i in x] for x in bad]
        prices = [min(fee(v, tests), fee(v ^ FULL, tests)) for v in tests]
        optimum = {}
        impossible = {}
        for mask in range(1 << 11):
            score = (sum(x for j, x in enumerate(prices) if mask >> j & 1), mask.bit_count(), mask)
            for mode in ("exact", "erased", "wrong"):
                if mode in optimum and optimum[mode] <= score:
                    continue
                for i, w in enumerate(words):
                    if mode == "erased":
                        diff = (w[0] ^ w[1]) | (w[0] ^ w[2])
                        missing = (diff & mask).bit_count() < 2
                    else:
                        missing = admissible(w, mask, int(mode == "wrong")) is not None
                    if missing:
                        if mask == 2047:
                            impossible[mode] = [i, w]
                        break
                else:
                    optimum[mode] = score
        samples.append(
            dict(
                placement=placement,
                address=sorted(mapping.items()),
                prices=prices,
                triples=words,
                optimum=optimum,
                blocked=impossible,
            )
        )
    return samples


def bad_classes(values):
    # Enumerate inclusion-minimal obstructions on the distinct sets of replies.
    classes = sorted(set(values))
    bad = []
    for size in range(2, len(classes) + 1):
        for row in combinations(classes, size):
            if meet(row):
                continue
            if all(meet(x for x in row if x != y) for y in row):
                bad.append(row)
    return bad


def risk(tests, values):
    # A direct received-transcript check on all 44 addresses and 11 probes.
    words = [encode(tests, i) for i in range(44)]
    failed = []
    for erased in (True, False):
        groups = {}
        for i, w in enumerate(words):
            for j in range(-1, 11):
                t = 1 << j if j >= 0 else 0
                address = (j, w & ~t) if erased else w ^ t
                groups.setdefault(address, []).append(i)
        witness = None
        for key, possible in groups.items():
            if not meet(values[i] for i in possible):
                minimal = list(possible)
                for t in possible:
                    if not meet(values[i] for i in minimal if i != t):
                        minimal.remove(t)
                witness = [key, minimal]
                break
        failed.append(witness)
    count = Counter()
    for b in bad_classes(values):
        count[len(b)] += 1
    return sorted(count.items()), failed


def jobs():
    previous = get("packing")
    controls = get("packing", XXIV)
    assert previous["keys"] == controls["keys"]
    work = []
    raw = []
    for cfg, row in zip(previous["tables"], controls["rows"]):
        assert cfg["joint"] == row["joint"]
        prices = [[0] * 47 for _ in range(47)]
        for (i, j), v in zip(combinations(range(47), 2), row["costs"], strict=True):
            prices[i][j] = prices[j][i] = v[row["winner"]] - min(v)
        for triple, out in cfg["cases"]:
            keys = [v for i, v in enumerate(previous["keys"]) if i not in triple]
            tests = physical(keys)
            raw.append(" ".join(map(str, tests)))
            cases = []
            for e in out:
                eps = e["budget"]
                paired = states(triple, prices, eps)
                assert first(paired) == e["values"]
                for both, full in product((False, True), repeat=2):
                    v = replies(paired if both else first(paired), full)
                    cases.append(
                        (eps, both, full, v, e["choices"][full]["adaptive"] if not both else None)
                    )
                    raw.append(" ".join(map(str, v)))
            work.append((cfg["joint"], triple, tests, cases))
    return previous, work, str(len(work)) + "\n" + "\n".join(raw) + "\n"


def run(times, inputs):
    begin = perf_counter()
    before, work, source = jobs()
    times["prepare"] = perf_counter() - begin
    with TemporaryDirectory() as d:
        path = Path(d) / "price"
        begin = perf_counter()
        invoke(
            ["g++", "-O3", "-std=c++20", str(Path(__file__).with_suffix(".cpp")), "-o", str(path)],
            check=True,
        )
        times["compiler"] = perf_counter() - begin
        begin = perf_counter()
        data = invoke([str(path)], input=source, text=True, capture_output=True, check=True)
        times["search"] = perf_counter() - begin
    begin = perf_counter()
    rows = []
    lines = iter(data.stdout.splitlines())
    summary = Counter()
    raised = Counter()
    counts = Counter()
    info = Counter()
    for joint, triple, tests, cases in work:
        nodes = int(next(lines))
        details = []
        for eps, both, full, v, expected in cases:
            words = iter(map(int, next(lines).split()))
            answers = []
            key = (joint, eps, both, full)
            sizes = []
            for step, r in enumerate((0, 1, 11)):
                score = next(words)
                if expected is not None:
                    assert (score < 0) == (expected[step] is None)
                if score < 0:
                    answers.append(None)
                    sizes.append(-1)
                    continue
                d = next(words)
                path = [next(words) for j in range(next(words))]
                z = verify(tests, v, path, r)
                assert z[:2] == (score, d)
                if expected is not None:
                    assert d >= expected[step][0]
                    if d > expected[step][0]:
                        raised[*key, step] += 1
                answers.append([z, path])
                sizes.append(score)
            assert next(words, None) is None
            summary[*key, tuple(sizes)] += 1
            shape, failed = risk(tests, v)
            info[*key, tuple(bool(t) for t in failed)] += 1
            for n, m in shape:
                counts[*key, n] += m
            details.append(
                dict(budget=eps, both=both, full=full, answers=answers, shape=shape, failed=failed)
            )
        rows.append(dict(joint=joint, triple=triple, nodes=nodes, tasks=details))
    assert next(lines, None) is None
    times["replay"] = perf_counter() - begin
    begin = perf_counter()
    control = pilot(inputs, work[0][2])
    times["transfer"] = perf_counter() - begin
    return dict(
        control=before["control"],
        pilot=control,
        rows=rows,
        prices=sorted(summary.items()),
        raised=sorted(raised.items()),
        arity=sorted(counts.items()),
        noise=sorted(info.items()),
    )

"""Minimum numbers of permitted interval edits on the full starting population."""

from base64 import b64decode, b64encode
from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftysix import crosscuts as c
from ..fiftysix import lastcuts
from ..fortyseven.common import past
from .closing import compile_solver


def pack(data):
    for A, _, x, _, _ in data:
        overall = c.unions(A)(frozenset(x))
        symbols = sorted({a for adj in A.nodes for a, b in adj})
        sim = {v: k for k, v in enumerate(symbols)}
        assert len(sim) <= 1024 and max(symbols).bit_length() <= 64
        yield [len(symbols), len(A.nodes), A.total, *x, overall]
        yield symbols
        for i, row in enumerate(A.nodes[2:], 2):
            assert all(v < i for j, v in row)
            yield [len(row), *(z for a, b in row for z in (sim[a], b))]


def format_data(data):
    return "".join(" ".join(map(str, row)) + "\n" for row in pack(data))


def pack_table(symbols, roots, states):
    # Unsigned little-endian seven-bit chunks. No library-dependent codec.
    data = bytearray()
    for i, adj in enumerate(states, 2):
        for v in [len(adj) // 2, *adj]:
            while v >= 128:
                data.append(128 + (v & 127))
                v >>= 7
            data.append(v)
        assert not len(adj) % 2
        assert all(0 < b < i for b in adj[1::2])
    return {
        "symbols": symbols,
        "roots": roots,
        "size": len(states),
        "payload": b64encode(data).decode("ascii"),
    }


def unpack(table):
    blob = iter(b64decode(table["payload"], validate=True))

    def code():
        v = j = 0
        for x in blob:
            v += (x & 127) << j
            if x < 128:
                return v
            j += 7
        raise ValueError("truncated")

    T = [{}, {}]
    nums = [0, 1]
    for i in range(table["size"]):
        n = code()
        row = {code(): code() for _ in range(n)}
        assert len(row) == n and list(row) == sorted(row)
        nums.append(sum(nums[q] for q in row.values()))
        T.append(row)
    assert next(blob, None) is None
    return T, nums


def classifier(table):
    alphabet = [{x: j for j, x in enumerate(z)} for z in table["symbols"]]
    T, _ = unpack(table)

    def lookup(pairs):
        indices = [alphabet[0][x] * 1024 + alphabet[1][y] for x, y in pairs]

        def ok(u):
            for i in indices:
                u = T[u].get(i, 0)
                if not u:
                    return False
            return u == 1

        for j in (0, 1):
            values = table["roots"][22 * j : 22 * j + 22]
            if ok(values[-1]):
                return j, *(
                    next(i + 4 for i, u in enumerate(values[k : k + 11]) if ok(u))
                    for k in (0, 11)
                )
        raise ValueError("outside both opposite start populations")

    return lookup


def parse(text):
    rows, meet, gaps, roots, states = [], {0: [], 1: []}, [[], []], [], []
    for line in text.splitlines():
        tag, *data = line.split()
        a = list(map(int, data))
        if tag == "level":
            assert len(a) == 9 and a[0] == len(rows)
            rows.append(a)
        elif tag == "meet":
            j, t, *cs = a
            assert len(cs) == 11 and t == 4 + len(meet[j])
            meet[j].append(cs)
        elif tag == "gap":
            j, t, *word = a
            gaps[j].append(
                [t, list(map(list, zip(word[::2], word[1::2], strict=True)))]
            )
        elif tag == "index":
            roots = a
        else:
            assert tag == "state"
            states.append(a)
    assert len(rows) == 15 and all(len(meet[j]) == 11 for j in range(2))
    return rows, meet, gaps, roots, states


def prices(S, p, data, forward, reverse):
    left, M, gaps, r, u = parse(forward)
    right, N, other, roots, states = parse(reverse)
    assert M == N and gaps == other
    if r:
        assert r == roots and u == states
    assert len(roots) == 44
    assert [z[3:7] for z in left] == [z[3:7] for z in right]
    symbols = [sorted({a for adj in A.nodes for a, b in adj}) for A, *_ in data]
    table = pack_table(symbols, roots, states)
    lookup = classifier(table)
    _, nums = unpack(table)
    runs = []
    previous = past(56, "crosscuts")
    for j in range(2):
        sample = previous["groups"][j]
        table_j = M[j]
        actual = [z[-1] for z in table_j]
        wanted = table_j[-1]
        assert wanted == sample["prep"] and wanted[-1] == actual[-1] == sample["size"]
        assert list(zip(actual, wanted, strict=True)) == [
            tuple(z[3 + 2 * j : 5 + 2 * j]) for z in left[4:]
        ]
        assert [nums[k] for k in roots[22 * j : 22 * j + 22]] == actual + wanted
        dist = []
        savings = Counter()

        def f(a, b, m=table_j):
            return 0 if min(a, b) < 0 else m[a][b]

        for a, b in ((a, b) for a in range(11) for b in range(11)):
            n = f(a, b) - f(a - 1, b) - f(a, b - 1) + f(a - 1, b - 1)
            assert n >= 0 and (a <= b or n == 0)
            if n:
                dist.append([4 + a, 4 + b, n])
                savings[b - a] += n
        assert sum(savings.values()) == wanted[-1]
        for t, word in gaps[j]:
            side, v, w = lookup(word)
            assert j == side and v <= t < w
        checks = []
        for word in (sample["example"], sample["last"], gaps[j][0][1]):
            side, v, w = lookup(word)
            assert j == side
            checks.append([v, w])
        date, start = gaps[j][0]
        d, pairs, script = lastcuts.price(
            S, p, list(zip(*start, strict=True)), date + 1
        )
        assert d == date == checks[-1][0]
        runs.append(
            {
                "actual": actual,
                "prepared": wanted,
                "distribution": dist,
                "savings": sorted(savings.items()),
                "improved": wanted[-1] - savings[0],
                "credits": sum(x * n for x, n in savings.items()),
                "witnesses": checks,
                "early": [start, pairs, script],
            }
        )
    return {"table": table, "orders": [left, right], "populations": runs}


def run(times, inputs):
    S, P = list(c.source())[2][2:]
    data = c.prepare(S, P[1])
    payload = format_data(data)
    with TemporaryDirectory() as d:
        solver = compile_solver(d, "_allstart")
        runs = [
            check_output(
                [solver, str(i), "2700000", "14", "emit"], text=True, input=payload
            )
            for i in range(2)
        ]
    return prices(S, P[1], data, *runs)

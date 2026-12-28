"""Variable action deadlines and a length field that itself may take the one error."""

from pathlib import Path
from subprocess import check_output

from ..fiftyfive.stopaddress import centres
from ..fiftythree.queries import outcome


def compile_solver(path):
    check_output(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-march=native",
            str(Path(__file__).with_suffix(".cpp")),
            "-o",
            path,
        ]
    )


def instance(V, A, extra=False):
    choices = list(map(tuple, A))
    if extra:
        choices.append((1, 5))
    all_sets = {x: outcome(R, (0, 1), "pick") for w, x, R in V}
    assert len(V) == len(all_sets)
    columns = {
        z: {x for x, F in all_sets.items() if z in F}
        for z in set.union(*all_sets.values())
    }
    if extra or len(A) != 4:
        assert all(any(f <= columns[z] for z in choices) for f in columns.values())
    assert all({z} in all_sets.values() for z in map(tuple, A))
    rows = sorted(
        (sum(1 << j for j, z in enumerate(choices) if z in F), x)
        for x, F in all_sets.items()
    )
    return rows, len(choices)


def solve(exe, V, A, queries, extra=False):
    rows, n = instance(V, A, extra)
    parts = [f"{len(rows)} {n} {max(x for m, x in rows).bit_length()}"]
    parts.extend(f"{x} {b}" for b, x in rows)
    for target, cap, p, q in queries:
        assert len(p) == len(q) == n
        parts.append(" ".join(map(str, [target, cap, *p, *q])))
    it = iter(
        check_output([str(exe)], input="\n".join(parts) + "\n", text=True).splitlines()
    )
    sol = []
    for _ in queries:
        ok, calls, states, length = map(int, next(it).split())
        nodes = [list(map(int, next(it).split())) for _ in range(length)]
        sol.append([ok, calls, states, nodes])
    assert not list(it)
    return sol


def books(p, q, bits):
    # Every decision gets a protected word and possibly a shorter post-lie one.
    assert all(b <= a for a, b in zip(p, q, strict=True))
    spans = sorted(set(p + q))
    sensitive = sorted(set(p))
    if bits < 0:
        headers = {k: i for i, k in enumerate(spans)}
    else:
        H = centres(bits)
        assert len(H) >= len(sensitive)
        headers = dict(zip(sensitive, H))
        for k in spans:
            if k not in headers:
                h = next(
                    z
                    for z in range(1 << bits)
                    if z not in headers.values()
                    and all((z ^ headers[j]).bit_count() > 1 for j in sensitive)
                )
                headers[k] = h
    words = []
    for i, k in enumerate(p):
        words.append([k, centres(k)[p[:i].count(k)]])
    raw = []
    for i, k in enumerate(q):
        if p[i] == k:
            raw.append(words[i])
        else:
            t = next(
                t
                for t in range(1 << k)
                if [k, t] not in raw
                and all(l != k or (u ^ t).bit_count() > 1 for l, u in words)
            )
            raw.append([k, t])
    return sorted(headers.items()), words, raw


def replay(V, A, T, book, bits):
    H, words, raw = book
    header = dict(H)
    lengths = {}
    heard = {}
    histogram = {}
    peak = 0
    paths = []
    true = set()
    for w, x, R in V:
        F = outcome(R, (0, 1), "pick")
        for flip in range(30):
            d = i = 0
            while T[i][0] >= 0:
                k, a, b = T[i]
                d += 1
                i = b if ((x >> k & 1) ^ (d == flip)) else a
            if flip == 0:
                truthful = d
                true.add(i)
            j = T[i][1]
            assert tuple(A[j]) in F
            paths.append((d, i, flip, F))
            if flip == truthful:
                break
    for d, i, flip, F in paths:
        j = T[i][1]
        l, w = (words if i in true else raw)[j]
        address = header[l]
        peak = max(peak, d + l)
        mode = 0 if not flip else 1 if i in true else 2
        histogram[mode, d, l] = histogram.get((mode, d, l), 0) + 1
        received = [(address, w)]
        if not flip:
            assert i in true
            received.extend((address, w ^ (1 << k)) for k in range(l))
            received.extend((address ^ (1 << k), w) for k in range(bits))
        for v, z in received:
            # Infer the stopping boundary before looking at payload bits.
            assert lengths.setdefault(v, l) == l
            result = heard.setdefault((v, z), [j, set(F), 0])
            result[1].intersection_update(F)
            result[2] += 1
            assert j == result[0] and tuple(A[j]) in result[1]
    return [
        peak,
        len(heard),
        sum(r[2] for r in heard.values()),
        min(len(r[1]) for r in heard.values()),
        sorted(histogram.items()),
    ]


def build(exe, V, A, cases):
    commands = [(0, c, p, q) for c, p, q, bits in cases]
    certificates = solve(exe, V, A, commands)
    answers = []
    for (c, p, q, bits), (ok, calls, states, tree) in zip(
        cases, certificates, strict=True
    ):
        assert ok
        streams = []
        for b in bits:
            book = books(p, q, b)
            check = replay(V, A, tree, book, b)
            assert check[0] == c
            streams.append([b, book, check])
        answers.append(
            {
                "calls": calls,
                "states": states,
                "tree": tree,
                "bill": c,
                "protected": p,
                "spent": q,
                "books": streams,
            }
        )
    return answers


def rejection(exe, V, A, queries, extra=False):
    stats = solve(exe, V, A, queries, extra)
    assert not any(v[0] for v in stats)
    return [[*q, x[1], x[2]] for q, x in zip(queries, stats, strict=True)]


def test_truth(exe, V, A, deadlines, extra=False):
    z = [0] * (len(A) + int(extra))
    queries = [(sum(1 << i for i in S), T, z, z) for T, S in deadlines]
    return rejection(exe, V, A, queries, extra)

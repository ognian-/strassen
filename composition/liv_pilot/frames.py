"""Two fixed nine-name predictors. A checkpoint stores a directed edge."""

from collections import Counter
from functools import cache
from itertools import pairwise, product
from math import comb

from .bytebook import P, gamma, pack
from .shells import index, point

L, G = 1, 2
START = 1, 2
VALUES = P[:9]


@cache
def change(mode, state, j):
    i, _ = state
    if not j or i == j:
        return state
    if mode == L:
        u = 1 if j > i else -1
        return j, j + u if 1 <= j + u <= 9 else j - u
    x, y = point(i)
    a, b = point(j)
    if abs(a - x) >= abs(b - y):
        u, v = (1 if a > x else -1), 0
    else:
        u, v = 0, (1 if b > y else -1)
    q = index(a + u, b + v)
    return j, q if q <= 9 else index(a - u, b - v)


def record(q, x, j):
    if j == 0:
        return "0" + format(x, "08b")
    prefix = "10" if j == q else "11" + format(j - 1 - int(j > q), "03b")
    return prefix + gamma(x - VALUES[j - 1])


def header(mode, n):
    value = 4 * n + mode
    buf = bytearray()
    while value >= 128:
        buf.append(128 + (value & 127))
        value >>= 7
    buf.append(value)
    return bytes(buf)


def emit(mode, data, choices=()):
    if mode == 0:
        return header(0, len(data)) + bytes(data), [8] * len(data)
    state = START
    words = []
    for x, j in zip(data, choices, strict=True):
        words.append(record(state[1], x, j))
        state = change(mode, state, j)
    return header(mode, len(data)) + pack("".join(words)), list(map(len, words))


def decode(blob):
    h = 0
    for i, u in enumerate(blob):
        h |= (u & 127) << (7 * i)
        if u < 128:
            break
    else:
        raise ValueError("truncated header")
    n, mode = divmod(h, 4)
    if mode == 3 or header(mode, n) != blob[: i + 1]:
        raise ValueError("invalid header")
    if mode == 0:
        if n != len(blob) - i - 1:
            raise ValueError("wrong literal length")
        return blob[i + 1 :]
    stream = "".join(f"{z:08b}" for z in blob[i + 1 :])
    pos = 0

    def read(w):
        nonlocal pos
        pos += w
        if pos > len(stream):
            raise ValueError("truncated stream")
        return int(stream[pos - w : pos], 2) if w else 0

    out = bytearray()
    state = START
    for _ in range(n):
        if not read(1):
            out.append(read(8))
            continue
        j = state[1]
        if read(1):
            r = 1 + read(3)
            j = r + int(r >= j)
        k = 0
        while not read(1):
            k += 1
            if k > 8:
                raise ValueError("correction too long")
        z = (1 << k) + read(k)
        x = VALUES[j - 1] + (z // 2 if z % 2 else -(z // 2))
        if not 0 <= x < 256:
            raise ValueError("invalid reconstructed value")
        out.append(x)
        state = change(mode, state, j)
    if stream[pos:] != "0" * ((-pos) % 8):
        raise ValueError("trailing data")
    return bytes(out)


@cache
def transitions(mode, state, x):
    return [(len(record(state[1], x, j)), j, change(mode, state, j)) for j in range(10)]


@cache
def paths(mode, data, state=START):
    if not data:
        return 0, [()]
    possible = [
        (price, j, paths(mode, data[1:], s))
        for price, j, s in transitions(mode, state, data[0])
    ]
    m = min(b + later for b, j, (later, _) in possible)
    return m, [
        (j, *w) for b, j, (later, sub) in possible if b + later == m for w in sub
    ]


def bill(mode, data, w):
    s = START
    h = 0
    for j, x in zip(w, data, strict=True):
        a, _, s = transitions(mode, s, x)[j]
        h += a
    return h


def greedy(mode, data):
    w = []
    s = START
    for x in data:
        _, j, s = min(transitions(mode, s, x))
        w.append(j)
    return tuple(w)


def cases(data):
    def item(mode, w=()):
        raw, lens = emit(mode, data, w)
        assert decode(raw) == bytes(data)
        return [list(w), lens, sum(lens), raw.hex()]

    line, shape = [paths(mode, data)[1] for mode in (L, G)]
    return {
        "data": list(data),
        "literal": item(0),
        "line": [item(L, w) for w in line],
        "square_same": [item(G, w) for w in line],
        "square": [item(G, w) for w in shape],
        "greedy": item(G, greedy(G, data)),
    }


def scan(n):
    count = Counter()
    for data in product(range(26), repeat=n):
        l, H = paths(L, data)
        g, K = paths(G, data)
        if g >= l:
            continue
        count["lower"] += 1
        if any(bill(G, data, w) <= l for w in H):
            continue
        count["switch"] += 1
        if bill(G, data, greedy(G, data)) <= g:
            continue
        count["greedy_misses"] += 1
        if all(x in VALUES for x in data):
            count["own_names"] += 1
            if (
                len(H) == len(K) == 1
                and 0 not in H[0] + K[0]
                and (g + 7) // 8 < (l + 7) // 8
            ):
                count["strict_file"] += 1
                assert data == (5, 2, 7)
    paths.cache_clear()
    return [
        count[k]
        for k in ("lower", "switch", "greedy_misses", "own_names", "strict_file")
    ]


def checkpoints(mode):
    # Witness every directed edge by a uniquely best encoded prefix.
    seen = {}
    for n in range(1, 4):
        for data in product(VALUES, repeat=n):
            h, words = paths(mode, data)
            if len(words) == 1:
                s = START
                for j in words[0]:
                    s = change(mode, s, j)
                seen.setdefault(s, [list(data), list(words[0]), h])
    assert len(seen) == (16 if mode == L else 24)
    assert all(change(mode, s, j) in seen for s in seen for j in range(10))
    assert {q for i, q in seen} == set(range(1, 10))
    for s in seen:
        _i, q = s
        w = change(mode, s, q)
        continuation = VALUES[q - 1], VALUES[w[1] - 1]
        assert paths(mode, continuation, s)[0] == 6
        assert all(paths(mode, continuation, z)[0] > 6 for z in seen if z != s)
    return [[list(s), *seen[s]] for s in sorted(seen)]


def step(mode, d, x):
    # Count the minimum paths to each checkpoint, clipping above two.
    new = {}
    for s, (h, m) in d.items():
        for b, j, t in transitions(mode, s, x):
            prev, count = new.get(t, (10**6, 0))
            if h + b < prev:
                new[t] = h + b, m
            elif h + b == prev:
                new[t] = prev, min(2, m + count)
    base = min(a for a, n in new.values())
    return base, {s: (a - base, n) for s, (a, n) in new.items() if a <= base + 6}


ENDINGS = (2, 7, 7), (17, 2, 7)


def delay(mode):
    d = {START: (0, 1)}
    log = []
    for x in (2, 23, 23, 23):
        b, d = step(mode, d, x)
        log.append([b, [[*s, *d[s]] for s in sorted(d)]])
    assert step(mode, d, 23) == (6, d)
    suffix = []
    for s, (a, n) in sorted(d.items()):
        row = []
        for w in ENDINGS:
            extra, paths_end = paths(mode, w, s)
            row.append([a + extra, n * len(paths_end)])
        suffix.append([list(s), *row])
    return {"fronts": log, "finish": suffix}


def ranked(word):
    # The count, then the colex rank of its set of ones.
    J = [i for i, b in enumerate(word) if b]
    t = sum(comb(i, j) for j, i in enumerate(J, 1))
    w = (comb(len(word), len(J)) - 1).bit_length()
    return format(len(J), f"0{len(word).bit_length()}b") + (
        format(t, f"0{w}b") if w else ""
    )


def unranked(bits, n):
    t = n.bit_length()
    s = int(bits[:t], 2)
    a = int(bits[t:] or "0", 2)
    seq = [0] * n
    for i in reversed(range(n)):
        if s and comb(i, s) <= a:
            seq[i] = 1
            a -= comb(i, s)
            s -= 1
    assert a == s == 0 and bits == ranked(seq)
    return seq


def excursions():
    # A fork at label 2, with leaves 3 and 9. Dwell three copies at each return.
    samples = ([0, 1] * 16, [0, 0, 1, 1] * 8)

    def tape(seq):
        return [2, 2, 2] + [x for bit in seq for x in (3 if bit == 0 else 9, 2, 2, 2)]

    a, b = map(tape, samples)

    def windows(v, n):
        return Counter(tuple(v[i : i + n]) for i in range(len(v) - n + 1))

    assert all(windows(a, k) == windows(b, k) for k in range(1, 5))
    assert windows(a, 5) != windows(b, 5)
    files = []
    for word in samples:
        steps = [int(a == b) for a, b in pairwise(word)]
        absolute = ranked(word)
        relative = str(word[0]) + ranked(steps)
        assert unranked(absolute, 32) == word
        z = int(relative[0])
        recv = [z]
        for same in unranked(relative[1:], 31):
            z ^= 1 - same
            recv.append(z)
        assert tape(recv) == tape(word)
        prefix = "00000100000" + "011"  # gamma(32), gamma(3)
        f = [
            prefix + tag + body
            for tag, body in zip(
                ("00", "01", "10"), ("".join(map(str, word)), absolute, relative)
            )
        ]
        files.append(
            {
                "reversals": sum(steps),
                "bits": [len(s) for s in f],
                "hex": [pack(s).hex() for s in f],
            }
        )
    return files


def run():
    panel = [scan(n) for n in range(1, 4)]
    assert panel == [[0, 0, 0, 0, 0], [83, 2, 1, 0, 0], [4166, 718, 280, 3, 1]]
    examples = [
        cases(d)
        for d in (
            (9, 8),
            (5, 2, 7),
            (0, 15, 15),
            (0, 15, 15, 2),
            (0, 15, 15, 2, 13),
            (0, 15, 15, 2, 3),
            (7, 7, 5),
            (9, 19, 23),
        )
    ]
    turns = {}
    for mode in (L, G):
        turns[str(mode)] = {"states": checkpoints(mode), "delay": delay(mode)}
        paths.cache_clear()
    for k in (3, 7, 11, 15, 31, 63):
        for i, w in enumerate(ENDINGS):
            data = (2,) + (23,) * k + w
            h, c = paths(G, data)
            assert h == 6 * k + 22 and h % 8 == 0 and len(c) == 1 and c[0][0] == 2 - i
            assert paths(L, data)[0] == h + 1
            blob, fees = emit(G, data, c[0])
            assert 0 not in c[0] and sum(fees) == h and decode(blob) == bytes(data)
            assert len(blob) < len(emit(0, data)[0])
            if k == 3:
                examples.append(cases(data))
            paths.cache_clear()
    return {
        "counts": panel,
        "examples": examples,
        "modes": turns,
        "forks": excursions(),
    }

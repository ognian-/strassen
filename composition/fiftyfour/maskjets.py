"""Minimum additional positional readings for labelled historical decisions."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ._editables import historical, ids, live, six, ten


def prefix(v):
    # First period of the finite word of labels, including a partial end.
    v = v.tolist()
    p = [0] * len(v)
    for i in range(1, len(v)):
        h = p[i - 1]
        while h and v[i] != v[h]:
            h = p[h - 1]
        p[i] = h + (v[i] == v[h])
    r = len(v) - p[-1]
    assert v[r:] == v[:-r]
    return r


def rank(v):
    # Nonzero Walsh frequencies of an injective integer encoding
    # span precisely the annihilator of its period subgroup.
    w = v.copy()
    for i in range(len(v).bit_length() - 1):
        m = w.reshape(-1, 2, 1 << i)
        a = m[:, 0].copy()
        m[:, 0] += m[:, 1]
        m[:, 1] = a - m[:, 1]
    R = {}
    for p in np.nonzero(w)[0].tolist():
        while p:
            k = p.bit_length() - 1
            if k not in R:
                R[k] = p
                break
            p ^= R[k]
    return len(R)


def words():
    for n, cases in ((6, 170), (10, 1), (14, 24)):
        data = []
        for i in range(cases):
            if n == 6:
                G = six(i)
                book = {
                    t: G[:, :, :, j]
                    for j, t in enumerate(
                        ("arrival", "prediction", "error", "cost", "mask")
                    )
                }
            elif n == 10:
                book = {"cubic": ten()}
            else:
                book = historical(i)
            for name, v in book.items():
                target = ids(v)
                future = live(target)
                info = [
                    len(set(target)),
                    len(set(future)),
                    rank(target),
                    int(future[0]).bit_count(),
                ]
                for j in (0, 1):
                    a, b = target, future
                    if j:
                        p = np.array(
                            [int(f"{k:0{n}b}"[::-1], 2) for k in range(1 << n)]
                        )
                        a, b = target[p], future[p]
                    data.append(([i, name, j, *info, prefix(a), prefix(b)], a, b))
        tasks = []
        flags = []

        def emit(*v, tasks=tasks):
            tasks.append(
                str(len(v) - 1) + " " + " ".join(map(str, np.concatenate(v).tolist()))
            )

        for key, a, b in data:
            emit(a)
            emit(b)
            if n == 14 and key[1] == "ties":
                t = historical(key[0])["ties"][:, :, 0, :].reshape(-1, 24)
                if key[2]:
                    t = t[p]
                x = 1 << np.arange(24)
                emit((t == 1) @ x, (t == 2) @ x)
                flags.append(True)
            else:
                flags.append(False)
        yield n, data, flags, [f"{n} {len(tasks)}", *tasks]


def run(times, inputs):
    requests = list(words())
    tape = "\n".join(z for n, data, flags, words0 in requests for z in words0) + "\n"
    with TemporaryDirectory() as d:
        path = Path(d) / "measure"
        check_output(
            ["g++", "-O3", "-std=c++20", Path(__file__).with_suffix(".cpp"), "-o", path]
        )
        raw = check_output([path], input=tape.encode())
    it = iter(raw.decode().splitlines())
    out = {"inputs": sha256(tape.encode()).hexdigest()}
    for n, data, flags, _ in requests:
        width, groups, pairs = map(int, next(it).split())
        assert width == n
        table = []
        count = Counter()
        for (key, a, b), flag in zip(data, flags, strict=True):
            rows = [list(map(int, next(it).split())) for _ in range(2 + flag)]
            assert rows[0][2] <= rows[1][2] and key[5] <= key[6]
            for j, r in enumerate(rows):
                count[key[1], j, r[1], r[2]] += 1
                assert len(r) == 5 + 2 * r[2]
            table.append([*key, rows])
        out[str(n)] = {
            "raw": [groups, pairs],
            "counts": [[*k, c] for k, c in sorted(count.items())],
            "table": table,
        }
    assert next(it, None) is None
    return out

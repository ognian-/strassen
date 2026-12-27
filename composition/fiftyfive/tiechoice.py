"""Sharp depth and total excess of tree queries after the capped repair."""

from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour.namepolicies import axes, subsets, unrank
from ..fiftythree.walks import source
from ..fortyseven.common import get
from ._paidnames import MOVABLE, REP

REQUIRES = ("tiechambers",)


def native(name, text):
    with TemporaryDirectory() as d:
        path = Path(d) / name
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(__file__).with_name(name + ".cpp"),
                "-o",
                path,
            ]
        )
        out = check_output([path], text=True, input=text)
        return [list(map(int, t.split())) for t in out.splitlines()]


def readings(keys):
    x = np.array([unrank(int(i)) for i in keys])
    tests = []
    contents = []
    for j, trees in enumerate(axes()):
        T = [subsets(t) for t in trees]
        for q in sorted(set.union(*T)):
            b = np.array([q in row for row in T])[x[:, j]]
            if b.any() and not b.all():
                tests.append([j, list(q)])
                contents.append(b)
    return tests, np.asarray(contents, dtype=np.int64)


def vector(x):
    return int.from_bytes(np.packbits(x, bitorder="little").tobytes(), "little")


def prices(rows):
    data = native("tiegraph", source() + "".join(f"{r[0]} {r[3]}\n" for r in rows))
    n = len(rows)
    assert [r[0] for r in rows] == [x[0] for x in data[:n]]
    rules = data[n + 1 :]
    roots = sorted({x[1] for x in data[:n]})
    assert data[n][0] == -1 and len(rules) == data[n][2]
    text = f"{len(rules)} {len(roots)}\n" + " ".join(map(str, roots)) + "\n"
    text += "".join(
        str(len(v) // 2) + " " + " ".join(map(str, v)) + "\n" for v in rules
    )
    values = np.asarray(native("tietally", text))
    freq = values[:, 0]
    sig = values[:, 11:]
    tag = np.asarray([roots.index(x[1]) for x in data[:n]])
    Z = np.array(rows)
    assert freq.sum() == 3628800
    assert np.array_equal((freq @ sig)[tag], Z[:, 5] - Z[:, 3] * freq.sum())
    assert np.array_equal(sig.max(0)[tag], Z[:, 4] - Z[:, 3]) and not sig.min(0).any()
    assert np.all(np.sort(values[:, 1:11], axis=1) == np.array(MOVABLE))
    audit = {
        "leaves": data[n][1],
        "slots": tag.tolist(),
        "roots": roots,
        "graph": rules,
        "vectors": len(values),
        "digest": sha256(values.astype("<i8").tobytes()).hexdigest(),
    }
    return values, tag, audit


def two(A, V, tags):
    # All products and partial sums fit the exact integer range of float32.
    n = len(A)
    pairs = []
    for k in range(V.shape[1]):
        t = A[:, tags == k]
        pairs.append(t @ t.T)
    z = V.astype(np.float32)
    assert V.max() * len(tags) * 4 < 2**24
    D = (z @ np.array(pairs, dtype=np.float32).reshape(len(pairs), -1)).reshape(
        -1, n, n
    )
    C = np.diagonal(D, axis1=1, axis2=2)
    fixed = (V @ np.bincount(tags)).astype(np.float32)
    one = C.min(0) + (fixed[:, None] - C).min(0)
    first = D.min(0) + (C[:, :, None] - D).min(0)
    second = (C[:, None, :] - D).min(0) + (
        fixed[:, None, None] - C[:, :, None] - C[:, None, :] + D
    ).min(0)
    adaptive = first.min(1) + second.min(1)
    j = int(adaptive.argmin())
    a = int(first[j].argmin())
    b = int(second[j].argmin())
    leaves = []
    for mask in (
        A[j] & A[a],
        A[j] & (1 - A[a]),
        (1 - A[j]) & A[b],
        (1 - A[j]) & (1 - A[b]),
    ):
        score = V @ np.bincount(tags, weights=mask, minlength=V.shape[1]).astype(int)
        leaves.append([int(mask.sum()), int(score.argmin()), int(score.min())])
    assert sum(x[-1] for x in leaves) == int(adaptive.min())
    return {
        "minimum": [int(t.min()) for t in (fixed, one, first + second, adaptive)],
        "node": [j, a, b],
        "leaves": leaves,
    }


def query(A, tags, maximal):
    n = len(tags)
    masks = [vector(v) for v in A]
    rows = [vector(tags == h) for h in range(tags.max() + 1)]
    full = (1 << n) - 1

    @cache
    def choose(active):
        demand = sum(1 << j for j, mask in enumerate(rows) if active & mask)
        return next((g for g in maximal if not demand & ~g), None)

    @cache
    def fit(active, depth):
        choice = choose(active)
        if choice is not None:
            return [choice]
        if not depth:
            return None
        work = []
        for j, q in enumerate(masks):
            a = active & q
            b = active ^ a
            if a and b:
                work.append((max(a.bit_count(), b.bit_count()), j, a, b))
        for _, j, a, b in sorted(work):
            if a.bit_count() < b.bit_count() and not fit(b, depth - 1):
                continue
            y = fit(a, depth - 1)
            if y and (z := fit(b, depth - 1)):
                return [j, y, z]
        return None

    for d in range(len(A) + 1):
        tree = fit(full, d)
        if tree:
            break
    words = A.T.astype(np.uint64) @ (np.uint64(1) << np.arange(len(A), dtype=np.uint64))
    pairs = set()
    for i, j in combinations(range(len(rows)), 2):
        if choose(rows[i] | rows[j]) is None:
            pairs.update(
                map(int, np.bitwise_xor.outer(words[tags == i], words[tags == j]).flat)
            )
    clauses = []
    for mask in sorted(pairs, key=lambda q: (q.bit_count(), q)):
        if not any(x & ~mask == 0 for x in clauses):
            clauses.append(mask)

    @cache
    def hit(Q, left):
        v = next((x for x in clauses if not x & Q), None)
        if v is None:
            groups = {}
            for i, r in enumerate(words):
                k = int(r) & Q
                groups[k] = groups.get(k, 0) | (1 << i)
            t = next((z for z in groups.values() if choose(z) is None), None)
            if not t:
                return [Q, sorted((k, choose(z)) for k, z in groups.items())]
            v = sum(1 << i for i, r in enumerate(masks) if r & t and t & ~r)
        if left:
            while v:
                b = v & -v
                v ^= b
                if found := hit(Q | b, left - 1):
                    return found
        return None

    for h in range(d, len(A) + 1):
        restrict = hit(0, h)
        if restrict:
            break
    assert restrict[0].bit_count() == h
    return {"adaptive": [d, tree], "fixed": [h, *restrict], "obligations": clauses}


def run(times, inputs):
    z = get("tiechambers", inputs)
    rows = [r for r in z["records"] if r[3] < r[4]]
    tests, A = readings([r[0] for r in rows])
    V, tags, proof = prices(rows)
    F = V[:, 11:]
    total = F @ np.bincount(tags)
    hit = {}
    for i, v in enumerate(F):
        hit.setdefault(vector(v == 0), i)
    maximal = []
    for h in sorted(hit, key=lambda h: (-h.bit_count(), h)):
        if not any(h & ~g == 0 for g in maximal):
            maximal.append(h)
    cover = [
        (a, b) for a, b in combinations(maximal, 2) if a | b == (1 << F.shape[1]) - 1
    ]
    a, b = min(cover, key=lambda t: (sum(total[hit[h]] for h in t), t))
    ids = [int(total.argmin()), hit[a], hit[b]]
    assert V[ids, 1:11].tolist() == REP
    answers = two(A, F, tags)
    named = sorted(
        {*ids, *[r[1] for r in answers["leaves"]], *(hit[t] for t in maximal)}
    )
    out = query(A, tags, maximal)
    return {
        "proof": proof,
        "readings": tests,
        "coverage": [len(hit), len(maximal), len(cover)],
        "maximal": [[m, hit[m]] for m in maximal],
        "examples": [[i, V[i, 1:11].tolist(), F[i].tolist()] for i in named],
        "panel": ids,
        "two": answers,
        "answers": out,
    }

"""Group the inputs before making any measurement, then synthesize a decision tree."""

from collections import Counter, defaultdict
from hashlib import sha256
from struct import pack
from subprocess import check_output

from ._cutdata import rows

LEVELS = ("gap", "displacement", "both", "stem", "together", "separate")


def code(x, label):
    if label == "gap":
        return x.g
    if label == "displacement":
        return x.R
    if label == "stem":
        return x.G
    pair = tuple(17 * r + g for g, r in zip(x.g, x.R, strict=True))
    if label == "both":
        return pair
    if label == "together":
        return tuple(33 * b + m for b, m in zip(pair, x.G, strict=True))
    assert label == "separate"
    return pair + x.G


def classes(W, label, public):
    tokens = {}
    by = defaultdict(list)
    for x in W:
        key = (x.s, x.z if public else -1)
        y = tuple(tokens.setdefault(q, len(tokens)) for q in code(x, label))
        by[key].append(y)
    return by


def invoke(exe, n, by, public):
    pieces = []
    for A in by.values():
        if len(A) == 1:
            continue
        width = len(A[0])
        pieces.append(pack("<4I", n, width, int(not public), len(A)))
        pieces.extend(pack("<" + str(width) + "H", *v) for v in A)
    lines = iter(check_output([exe], input=b"".join(pieces)).splitlines())
    for key, A in by.items():
        if len(A) == 1:
            yield key, [1, 0, 0, 0, -1, 0, 0, 0, 1]
            continue
        rec = list(map(int, next(lines).split()))
        count, fixed, mask, d, q, _states, _left, _right, *leaves = rec
        assert d <= fixed and fixed == mask.bit_count()
        assert len(leaves) == d + 1 and sum(leaves) == count and leaves[-1] > 0
        assert d == 0 or 0 <= q < len(A[0])
        cols = [j for j in range(len(A[0])) if mask >> j & 1]
        assert count == len(set(A)) == len({tuple(v[j] for j in cols) for v in A})
        yield key, rec
    assert next(lines, None) is None


def table(exe, n, labels=LEVELS, public=False):
    W = rows(n)
    out = {}
    for l in labels:
        by = classes(W, l, public)
        out[l] = dict(invoke(exe, n, by, public))
    return out


def statistics(data, public):
    # Store every visible-weight case, then compact the much longer incoming list.
    by = {}
    for l, A in data.items():
        hist = Counter((k[0], v[1], v[3]) for k, v in A.items())
        worst = {}
        for s in sorted({k[0] for k in A}):
            pool = [(k, v) for k, v in A.items() if k[0] == s]
            worst[s] = max(
                pool, key=lambda kv: (kv[1][3], kv[1][1], kv[1][0], -kv[0][1])
            )
        gain = max(
            A.items(),
            key=lambda kv: (kv[1][1] - kv[1][3], kv[1][3], -kv[0][0], -kv[0][1]),
        )
        h = sha256()
        for k, r in sorted(A.items()):
            h.update(f"{k} {r}\n".encode())
        by[l] = {
            "worst": list(worst.values()),
            "gain": gain,
            "prices": [[*k, c] for k, c in sorted(hist.items())] if public else [],
            "sha256": h.hexdigest(),
            "states": sum(v[5] for v in A.values()),
        }
    return by


def compare(data, pairs):
    out = []
    for a, b in pairs:
        C = data[a]
        D = data[b]
        assert C.keys() == D.keys()

        def delta(k, C=C, D=D):
            return C[k][1] - D[k][1], C[k][3] - D[k][3]

        hist = Counter(delta(k) for k in C)
        top = max(C, key=lambda k: (delta(k)[1], delta(k)[0], -k[0], -k[1]))
        out.append(
            [a, b, [[*k, t] for k, t in sorted(hist.items())], top, C[top], D[top]]
        )
    return out

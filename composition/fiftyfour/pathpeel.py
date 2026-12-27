"""Exact price of an advance hint uniform in all geometrically legal suffixes."""

from collections import Counter
from hashlib import sha256

import numpy as np

from ._angular import check, digit, incidence, mask, refuse, rep, rows
from ._hintcode import common, conflict, palette, project, show, triple_proof
from ._pathfront import matrices
from ._pathpeel import Peel, compiler, layers, reproduce, short_words

CHOICES = {
    False: digit("01102213303332102330112020222133"),
    True: digit("00110111000010010010111110110101"),
}


def walks():
    T, A = matrices("square")
    T = T.astype(np.int16)
    A = A[1:].astype(np.int16)
    tests = 0
    report = []
    for h in CHOICES.values():
        check(h)
    with compiler() as lib:
        f = Peel(lib)
        for k, X in enumerate(layers()):
            total = int(X.sum(axis=1).max())
            assert total <= 6334
            status = []
            for o, parts in CHOICES.items():
                frames = rows(o)
                maxima = []
                ok = 0
                for r, B in enumerate(T if o else A):
                    V = X @ B.T
                    q = V.max(axis=1)
                    maxima.append(int(q.max()))
                    ok += int((q > 0).sum())
                    for h in parts:
                        G = incidence(frames[r], h)
                        bad = f.residual(X, q, G)
                        assert not bad.any(), (k, o, h, r + 1, np.flatnonzero(bad)[:5])
                        tests += len(X)
                        for j in (0, int(q.argmax())):
                            D, names = reproduce(G, X[j], int(q[j]))
                            assert not D
                            for a, F in enumerate(frames[r]):
                                if not h >> a & 1:
                                    continue
                                used = 0
                                for i in range(32):
                                    if F >> i & 1:
                                        assert not used & names[i]
                                        used |= names[i]
                                assert used.bit_count() == V[j, a]
                status.append([ok, maxima])
            report.append(
                [
                    k,
                    len(X),
                    total,
                    *status,
                    sha256(X.astype("<i2").tobytes()).hexdigest(),
                ]
            )
    assert len(report) == 32 and tests == 30 * sum(a[1] for a in report)
    return {
        "columns": "positive_tail_steps vectors largest_sum jump ordered digest",
        "layers": report,
        "residual_tests": tests,
        "vectors": tests // 30,
    }


def thresholds(binary):
    n = 6 if binary else 4
    obs = list(short_words(False, n, binary))
    T = triple_proof(obs)
    extra = []
    if not binary:
        # The omitted edges may be expensive even when every centre triple passes.
        D = {k: (q, U) for k, q, U in obs}
        for K, w in (
            ([4, 10, 16, 17], (2, 2, 2, 5)),
            ([22, 23, 26, 29], (2, 1, 1)),
            ([6, 11, 12, 28], (2, 3)),
        ):
            h = mask(i - 1 for i in K)
            q, U = D[w]
            P = conflict(common(project(U, h)), q)
            extra.append([h, w, q, P])
    lower = refuse(set(T) | {h for h, w, q, p in extra}, 3)
    # Shorter lengths can all use one shared three-name message.
    pattern = (
        "01102212202210100112111000122122"
        if binary
        else "01102212202210102112111000211202"
    )
    parts = digit(pattern)
    check(parts)
    trials = Counter()
    for w, q, U in obs:
        if len(w) >= n:
            continue
        for H in parts:
            t, _ = palette(project(U, H), q)
            trials[t] += 1
    return {
        "first_four": n,
        "parts_below": rep(parts),
        "trials": sorted(trials.items()),
        "lower": lower,
        "triples": show(T),
        "extras": extra,
    }


def run(times, inputs):
    result = walks()
    result["groups"] = {
        ("ordered" if o else "jump"): rep(parts) for o, parts in CHOICES.items()
    }
    for key, binary in (("exact", False), ("width", True)):
        result[key] = thresholds(binary)
    return result

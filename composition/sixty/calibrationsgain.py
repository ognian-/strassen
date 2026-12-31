"""The mandatory ceiling and all clipped contacts on the high Fox quadrant."""

import argparse
import json
from itertools import pairwise
from pathlib import Path

from gmpy2 import mpq as Q

from ..fiftyeight.calibrations_fox import cut
from ..fiftyfour._takeover import upper
from ..fiftysix.foxhold import clipped, mesh, order, score, vertices
from ..fiftythree._fox import bank, dot, tops, unpack
from ..fortyseven.common import past


def ceiling():
    K, A, B = bank()
    q, u = min((Q(order(v, 4), order(v, 1)), v) for v in vertices(4))
    threshold = []
    for j in (23, 35):
        cases = []
        for i, _, top, P in tops():
            assert i < 0
            pieces = [(P, 0)]
            for t in K:
                for s in (-1, 1):
                    f = tuple(
                        s * x * q.denominator - y * q.numerator
                        for x, y in zip(t, top, strict=True)
                    )
                    pieces = [
                        (w, r + h) for p, r in pieces for h, w in cut(p, f) if r + h < 5
                    ]
            for p, r in pieces:
                assert r == 4
                for _, W in cut(p, A[j]):
                    for v in W:
                        cases.append((Q(abs(dot(A[j], v)), dot(top, v)), v))
        low, v = min(cases)
        many = [
            i
            for i, t in enumerate(A)
            if i not in (15, 23, 26, 35) and abs(dot(t, v)) > q * order(v, 1)
        ]
        weak = [
            i
            for i, z in enumerate(B)
            if all(abs(dot(A[k], v)) <= q * order(v, 1) for k in unpack(z))
        ]
        threshold.append(
            [j, str(low), str(q / low) if low else None, list(map(str, v)), many, weak]
        )
        print(
            j, float(low), float(q / low) if low else None, many, weak[:2], flush=True
        )
    return {"q": str(q), "point": list(map(str, u)), "threshold": threshold}


def contact(a, b):
    V, E = mesh(a)
    A = bank()[1]
    C, _ = score(3, b, 1, Q(0))
    X = [Q(abs(dot(A[a], v)), order(v, 4)) for v in V]
    Y = [Q(dot(A[b], v), order(v, 4)) for v in V]
    lines = []

    def push(lo, hi, m, c, tag):
        if lo < hi and max(m * lo + c, m * hi + c) >= C:
            lines.append((lo, hi, m, c, tag))

    push(Q(0), Q(1), Q(0), C, (-1, -1))
    for j, x in enumerate(X):
        if x:
            push(Q(0), min(Q(1), x), abs(Y[j]) / x, Q(0), (j, j))
        push(x, Q(1), Q(0), abs(Y[j]), (j, j))
    for i, j in E:
        if X[i] > X[j]:
            i, j = j, i
        if X[i] == X[j]:
            continue
        slope = (Y[j] - Y[i]) / (X[j] - X[i])
        for s in (1, -1):
            push(X[i], min(X[j], Q(1)), s * slope, s * (Y[i] - slope * X[i]), (i, j))
    hull = []
    for lo, hi in pairwise(sorted({t for z in lines for t in z[:2]})):
        S = [(m, c, k) for l, r, m, c, k in lines if l <= lo < hi <= r]
        for x, i in upper([(m, c) for m, c, k in S], lo):
            if x >= hi:
                break
            if not hull or S[i] != hull[-1][1]:
                hull.append((x, S[i]))
    answers = []
    for i, (l, (m, c, tag)) in enumerate(hull):
        r = hull[i + 1][0] if i + 1 < len(hull) else Q(1)
        for t in {l, (l + r) / 2, r} - {Q(0)}:
            val, _v, _w = clipped(a, b, 1, 1, Q(0), 1 / t, X, list(map(abs, Y)))
            assert val == m * t + c
        answers.append([str(l), str(r), str(m), str(c), tag])
    print(a, len(answers), [(float(Q(t)), h) for t, _, _, _, h in answers], flush=True)
    return {"a": a, "b": b, "M": str(max(X)), "C": str(C), "N": answers}


def run():
    old = past(58, "calibrations_fox")
    return {
        "ceiling": ceiling(),
        "arcs": [contact(23, 35), contact(35, 23)],
        "caps": old["caps"],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")

"""Frozen versus specialized Pascal files with physical headers and pinned ranks."""

from hashlib import sha256
from itertools import combinations
from math import prod
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour._pascalstates import body, check, native, variants
from ..fiftyfour._passages import rank
from ..fiftyfour.pascaldata import unpack
from ..fortyseven.common import past


def partition(C):
    """Minimum total size for every set of clients with at most k menu entries."""
    m, n = C.shape
    M = np.where(C < 0, 10**9, C).astype(np.int64)
    totals = np.zeros((1 << n, m), np.int64)
    groups = [[0, 0, []]]
    for s in range(1, 1 << n):
        totals[s] = totals[s & (s - 1)] + M[:, (s & -s).bit_length() - 1]
        k = int(totals[s].argmin())
        groups.append([int(totals[s, k]), k, [s]])
    best = [row[0] for row in groups]
    how = [row[2] for row in groups]
    report = []
    for _ in range(1, n + 1):
        H = sorted([groups[q][1], q] for q in how[-1])
        assert sum(groups[q][0] for _, q in H) == best[-1]
        report.append([best[-1], H])
        if best[-1] == int(M.min(axis=0).sum()):
            break
        new = best.copy()
        sets = how.copy()
        for s in range(1, 1 << n):
            q = (s - 1) & s
            while q:
                t = groups[q][0] + best[s ^ q]
                if t < new[s]:
                    new[s] = t
                    sets[s] = [q, *how[s ^ q]]
                q = (q - 1) & s
        how, best = sets, new
    return report


def run(times, inputs):
    hist = past(55, "sloperefit")
    old = [f["fits"][1] for f in hist["files"]]
    widths = sorted(set(hist["menu"]).union(*(row["plan"][:2] for row in old)))
    pairs = list(combinations(widths, 2))
    raw = past(54, "pascaldata")

    def payload(choices, show):
        result = []
        for _, _, n, data, _ in raw:
            result.append(f"{n} {len(choices)} {show}\n")
            result.append(
                " ".join(
                    map(str, np.frombuffer(bytes.fromhex(data), dtype="<i2").tolist())
                )
            )
            result.append("\n" + "".join(f"{a} {b}\n" for a, b in choices))
        return "".join(result)

    with TemporaryDirectory() as d:
        folder = Path(d)
        exe = folder / "common"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-o",
                exe,
                Path(__file__).with_name("_sharedlengths.cpp"),
            ]
        )
        data = check_output([exe], input=payload(pairs, 0), text=True)
        M = np.fromstring(data, sep=" ", dtype=np.int64).reshape(len(old), len(pairs)).T
        for r, q in enumerate(old):
            assert M[pairs.index(tuple(q["plan"][:2])), r] == q["bytes"]
        menus = partition(M)
        ((joint, _),) = menus[0][1]
        a, b = pairs[joint]
        plans = check_output([exe], input=payload([(a, b)], 1), text=True).splitlines()
        fn = native(folder)
        receipt = []
        for i, ((_, _, X), row) in enumerate(zip(unpack(raw), plans, strict=True)):
            z, *raw_plan = map(int, row.split())
            blocks = [raw_plan[j : j + 5] for j in range(0, len(raw_plan), 5)]
            states = [q for _, q, *_ in blocks]
            P = [[h, u, v, k] for h, q, u, v, k in blocks]
            layout = (a, b, z, P)
            blob = variants(body(X, states, layout), layout, states, "select", pin=True)
            assert len(blob) == z == M[joint, i]
            orders = (
                np.array([len(X)], dtype=np.int32),
                np.arange(len(X), dtype=np.uint16),
            )
            recovered, ledger, flags = check(fn, blob, 0, orders)
            assert np.array_equal(recovered, np.asarray(X)[:, :2])
            assert flags == sum(1 << j for j, (h, *_) in enumerate(P[:-1]) if h == b)
            receipt.append(
                [
                    z,
                    blocks,
                    rank(a, b, len(X), P),
                    ledger.tolist(),
                    sha256(blob).hexdigest(),
                ]
            )
    return {
        "widths": widths,
        "joint": [a, b],
        "menus": menus,
        "old": [z["bytes"] for z in old],
        "rank_bits": [
            sum(t[2][1] for t in receipt),
            (prod(t[2][0] for t in receipt) - 1).bit_length(),
        ],
        "witness": receipt,
        "grid": M.tolist(),
    }

"""A common supply for every named axis and a freely chosen generator after loss."""

import numpy as np

from ..fiftysix._oriented import board
from ..fortyseven.common import get, past
from .supply import UNITS, check_labels, labels, probe
from .supplyloss import robust

REQUIRES = ("supply", "supplyloss")


def covering(X, fixed, charge):
    needed = fixed + (fixed > 0)
    options = [i for i in range(len(X)) if np.maximum(X[i], needed).sum() <= charge]
    total = [0] * (len(options) + 1)
    best = []

    def visit(prefix, volume, available):
        if prefix:
            total[len(prefix)] += 1
            q = int(robust(X[prefix], fixed).sum())
            if not best or q < best[0]:
                best[:] = [q, prefix]
        for j, i in enumerate(available):
            larger = np.maximum(volume, X[i])
            if int(larger.sum()) <= charge:
                visit([*prefix, i], larger, available[j + 1 :])

    visit([], needed, options)
    return {"singles": options, "rosters": total, "best": best}


def run(times, inputs):
    S = get("supply", inputs)
    T = get("supplyloss", inputs)
    _, W, _o, _r, P = board(7)
    A = W[P[:, 0]]
    v = np.array(past(56, "radiallag")["14"]["mixed"]["2/8"]["witness"])
    fixed = abs(A).max(axis=1)
    z = S["diagrams"][0]["lift"]
    bank = robust(abs(A @ z)[None, :], fixed)
    upper = int(bank.sum())
    assert T["full"][0][2] == upper
    answer = {"inventory": bank.tolist(), "upper": upper, "classes": []}
    all_reps = []
    for k in UNITS:
        reps, proof, tally = probe(A, v, k, upper - 1)
        answer["classes"].append([k, tally, proof])
        for z in reps:
            all_reps.append([int(abs(A @ z).sum()), k, z])
    order = sorted(all_reps)
    answer["lifts"] = order
    X = np.stack([abs(A @ z) for _, _, z in order])
    answers = covering(X, fixed, upper - 1)
    answer["tested"] = answers
    if answers["best"][0] < upper:
        bank = robust(X[answers["best"][1]], fixed)
    answer["margins"] = {
        name: int((np.array(p["availability"]) - bank).min())
        for name, p in S["supply"].items()
    }
    assert min(answer["margins"].values()) >= 0
    chosen = labels(7168, 1, 7, bank)
    check_labels(7168, 1, 7, chosen, bank)
    answer["records"] = chosen
    return answer

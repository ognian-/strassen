"""Price every triangle against 84. First try only shared clauses."""

from ..thirtyfive.digits import system, cut, extend, search, check
from .common import past
from concurrent.futures import ProcessPoolExecutor


def attempt(job):
    j, groups, A, B = job
    out = []
    for clauses in [sorted(set(A) & set(B)), A, B]:
        p = system(clauses, groups)
        cuts = cut(p)
        e = extend(p, cuts)
        v = []
        try:
            proof = search(e, 84, 301, witness=v)
        except ValueError as ex:
            assert ex.args[0][0] == "feasible"
            assert sum(i < p[0] for i in v) <= 84
            assert all(
                sum(i in v for i in x) - sum(i in v for i in y) >= b for b, x, y in p[2]
            )
            out.append(["feasible", [i for i in v if i < p[1]]])
            continue
        if proof["tree"] is None:
            out.append(["limit"])
            continue
        check(e, proof, 84)
        out.append(["verified", cuts, proof])
        if len(out) == 1:
            break
    return [j, out]


def run(times, inputs):
    A, B = [q["separate"][0] for q in past(30, "digits")]
    rows = past(34, "digits")[0]["rows"]
    with ProcessPoolExecutor(4) as pool:
        return list(
            pool.map(attempt, [(j, rows[j][0], A, B) for j in range(360, 400, 2)])
        )

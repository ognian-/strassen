"""One bad paid answer. Both questions reveal the graph side."""

from collections import Counter

from ..fortyseven.common import get

REQUIRES = ("jetpaths",)


def tables(data):
    codes = data["codes"]
    output = []
    for j in range(6):
        T = {}
        for case, profitable, row in codes:
            side = case[0]
            info = (side, profitable if side == j // 3 else None)
            assert T.setdefault(row[j], info) == info
        output.append(T)
    return output


def decode(codes, Q, errors):
    return {t for _, t, v in codes if sum(v[i] != a for i, a in Q) <= errors}


def challenge(data):
    codes = data["codes"]
    T = tables(data)
    paths = data["keys"][-1]
    assert len({k // 8 for k in paths}) == 6
    witnesses = data["keys"][2]
    for i, j in witnesses:
        assert codes[i][1] != codes[j][1]
    assert all(
        sum(codes[u][2][i] != codes[v][2][i] for u, v in witnesses) == 1
        for i in range(6)
    )
    tally = Counter()

    def visit(Q, side, used, bit, row):
        possibilities = decode(codes, Q, 1)
        assert bit in possibilities
        if len(possibilities) == 1:
            tally[len(Q), used] += 1
            return
        assert len(Q) < 4
        i = 3 * side + sum(j // 3 == side for j, _ in Q)
        assert i < 6 and i // 3 == side and all(i != j for j, _ in Q)
        # -1 is the single class of answers outside the table.
        answers = [row[i]] if used else [*T[i], -1]
        for a in answers:
            report = T[i].get(a, (0, None))[0]
            visit([*Q, (i, a)], report, used or a != row[i], bit, row)

    for _, bit, row in codes:
        visit([], 0, False, bit, row)
        for i in range(6):
            for a in [*T[i], -1]:
                damaged = [(j, a if i == j else row[j]) for j in range(6)]
                assert decode(codes, damaged, 1) == {bit}
    return {
        "questions": [[k, sorted(v.items())] for k, v in zip(paths, T, strict=True)],
        "witnesses": witnesses,
        "trials": [[*q, n] for q, n in sorted(tally.items())],
    }


def run(times, inputs):
    result = []
    for group in get("jetpaths", inputs)["contexts"]:
        result.append(challenge(group["addresses"]))
    return {"lanes": result}

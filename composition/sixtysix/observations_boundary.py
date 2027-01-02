"""Global determinant restrictions on the signed block extensions."""

from itertools import combinations as choose
from itertools import permutations

from ..fiftyseven.choicesbase import past
from ..sixtyfour.observations_scale import P
from ._write import emit

F = list(choose(range(6), 4))


def classify(a, b, u, v, miss):
    def diff(*s):
        return any((a | b) >> P.index(e) & 1 for e in choose(sorted(s), 2))

    def reliable(*s):
        return F.index(tuple(sorted(s))) not in miss

    for z, x, i, j, k, y in permutations(range(6)):
        if u.count(u[z]) != 1 or v.count(v[z]) != 1:
            continue
        if not diff(x, i) or diff(i, j, k):
            continue
        if reliable(z, x, i, j) and reliable(z, x, i, k) and reliable(x, i, j, k):
            return ["conditional", z, x, i, j, k, y]
    if len(set(u)) != 2 or len(set(v)) != 2:
        return []
    if max(u.count(i) for i in u) != 4:
        u, v = v, u
    for x, y, i, j, k, l in permutations(range(6)):
        if not (u[x] == u[y] != u[i] == u[j] == u[k] == u[l]):
            continue
        if not (v[x] == v[i] == v[j] != v[y] == v[k] == v[l]):
            continue
        if (
            reliable(x, i, j, k)
            and reliable(y, i, j, k)
            and reliable(x, i, k, l)
            and reliable(y, i, k, l)
        ):
            return ["strict", x, y, i, j, k, l]
    return []


def run():
    L = []
    for T in past(64, "observations_scale")["signs"]:
        H = []
        for j, (a, b, x, y, S) in enumerate(T["records"]):
            for miss, d in S:
                if d < 0:
                    H.append([j, miss, classify(a, b, x, y, miss)])
        assert len(H) == T["left"]
        L.append([T["omit"], T["extensions"], sum(not z for _, _, z in H), H])
    assert L[1][2] == 0
    return {"signed": L, "control": past(65, "observations_sensors")["families"][0]}


if __name__ == "__main__":
    emit(run)

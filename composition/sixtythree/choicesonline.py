"""Free reversible visits before an undisclosed future bill."""

from ..sixtytwo.choicesreverse import bits, fork, past, trial
from ._write import emit


def simulate(F, bills, allow):
    P, good, _W, A, _maps = F
    start = [good] * len(P)
    trace = [start]
    while True:
        nxt = start.copy()
        for x, K in enumerate(start):
            for y in bits(K):
                ok = True
                for adj in A:
                    if adj[x] & good & ~adj[y]:
                        ok = False
                        break
                    for z in bits(adj[x]):
                        if not adj[y] & start[z]:
                            ok = False
                            break
                        for mask in bills:
                            if mask >> z & 1:
                                reached = adj[y] & mask & good
                                if not reached & start[z] and not (
                                    allow and reached and start[z] >> y & 1
                                ):
                                    ok = False
                                    break
                        if not ok:
                            break
                    if not ok:
                        break
                if not ok:
                    nxt[x] ^= 1 << y
        if start == nxt:
            return [all(start[x] >> x & 1 for x in bits(good)), trace]
        trace.append(nxt)
        start = nxt


def run():
    F = fork(4)
    d = past(62, "choicesreverse")
    first = d["pairs"][0][2]
    A = first[1][2]
    B = first[2][2]
    alt = [*first[:2], [*first[2][:2], A], *first[3:]]
    paths = [trial(F, v) for v in [first, alt]]
    assert paths[0][1] and paths[1][1]
    # The second window fixes each legal order. A compulsory return
    # requires the old placement, a repeated first bill forbids it.
    assert paths[0][0][0] == paths[1][0][0] == [4, 1]
    assert [F[3][0][k] & F[1] for k in bits(F[1])] == [1 << k for k in bits(F[1])]
    assert A & 5 == 4 and B & 5 == 1
    policies = []
    for bank in ([A], [B], [A, B]):
        policies.append([bank, simulate(F, bank, False), simulate(F, bank, True)])
    repeated = []
    for i, Y in enumerate(past(61, "choicesboxes")["forks"][:2], 3):
        F = fork(i)
        masks = Y["masks"]
        outcomes = []
        for j in range(len(masks)):
            subset = masks[:j] + masks[j + 1 :]
            assert any(
                all(
                    all((mask >> q & 1) == 0 or mask >> r & 1 for q, r in enumerate(M))
                    for mask in subset
                )
                for M in F[-1]
            )
            outcomes.append(j)
        repeated.append([i, simulate(F, masks, True), len(outcomes)])
    old = past(61, "choicesboxes")["returned"]
    possible = []
    for w in old["words"]:
        possible.append([w[5], w[6], w[6] in old["deletions"]])
    return {
        "branches": [first, alt],
        "visits": paths,
        "strategy": policies,
        "lex": repeated,
        "deletions": possible,
    }


if __name__ == "__main__":
    emit(run)

"""Price two bit edits, a neutral suffix and one effective interruption."""

from ..sixtyone.choicesdispatch import Verify, corners, loads, past, route
from ._write import emit


def word(W, h, k, joint, extra):
    assert k >= h >= 15
    if not joint:
        return W[:35] + [903] * (extra + 2 * ((k - 14) // 2)) + W[35:]
    prefix = W[: 34 + h % 2]
    count = h + 20 + extra - len(prefix)
    different = h % 2 != k % 2
    assert count % 2 == 0
    return (
        prefix
        + [903] * (count + k - h - different)
        + [755] * different
        + W[35:]
        + [755] * (1 - k % 2)
    )


def run():
    base = past(61, "choicesdispatch")
    W = base["base"]
    assert W[34] == 755
    S = Verify()
    X, Y = (S.sums(corners[i]) for i in [1, 2])
    assert not X >> 755 & 1 and Y >> 755 & 1
    assert max(base["orders"][1]) >= 29
    records = []
    for h in (15, 16):
        for mixed in (False, True):
            for k in [h, h + 1, h + 2, h + 17] if mixed else [h, h + 2]:
                w = word(W, h, k, mixed, 2)
                p = loads(route(S, w, 1017), k)
                e = 2 * ((k - 14) // 2)
                total = 632 + 26 * (31 + e) - (8 if k % 2 else 22)
                assert len(w) == 60 + e
                assert (max(p), sum(p)) == (26, total + 24), (
                    h,
                    k,
                    mixed,
                    p,
                    sum(p),
                    total,
                )
                assert sum(not isinstance(x, int) for x in w) == 2
                if k == h:
                    A, B = w, p
                elif h % 2 or mixed or k % 2 == 0:
                    t = h + 22 + (not mixed and h % 2 == 0)
                    assert A[:t] == w[:t] and B[: t + 1] == p[: t + 1] and A[t] != w[t]
                records.append([h, mixed, k, w, p])
    interruptions = []
    for bit, _ in base["common"]:
        a = bit.bit_length() - 1
        # Date 34 has incoming and outgoing gain together, so deletion is legal.
        p = loads(route(S, W[:34] + [a, a] + W[34:], 1017), 15)
        assert max(p) > 26
        interruptions.append([a, max(p), sum(p)])
    return {"runs": records, "interrupted": interruptions}


if __name__ == "__main__":
    emit(run)

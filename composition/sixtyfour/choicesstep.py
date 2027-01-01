"""A charge commitment via an intermediate empty arm."""

from ..sixtythree.choicesroute import Verify, loads, past, route
from ._write import emit


def run():
    data = past(63, "choicesroute")
    S = Verify()
    W = past(61, "choicesdispatch")["base"]

    def common(h, k, mixed):
        if not mixed:
            return W[:35] + [903] * (2 * ((k - 14) // 2)) + W[35:]
        a = W[: 34 + (h % 2)]
        return (
            a
            + [903] * (k + 20 - len(a) - ((k - h) % 2))
            + [755] * ((k - h) % 2)
            + W[35:]
            + [755] * (1 - k % 2)
        )

    def split(w, i):
        j = next(j for j, x in enumerate(w) if not isinstance(x, int) and x[0] == i)
        a, b, c = w[j]
        p = 148 if i == 16 else 124
        return w[:j] + [[a, b, p], [a, p, c]] + w[j + 1 :]

    sample = []
    for h in (15, 16, 19, 20):
        for mixed in (False, True):
            K = [h, h + 1, h + 33] if mixed else [h, h + 2, h + 34]
            for a in (16, 64):
                group = []
                for k in K:
                    old = common(h, k, mixed)
                    w = split(old, a)
                    bill = loads(route(S, w, 1017), k)
                    cost = 632 + 26 * (31 + 2 * ((k - 14) // 2)) - (8 if k % 2 else 22)
                    assert max(bill) == 26 and sum(bill) == cost + 26
                    assert len(w) == k + 44 + (1 - k % 2)
                    group.append([w, bill])
                d = next(
                    i
                    for i, t in enumerate(zip(*(w for w, b in group)))
                    if any(x != t[0] for x in t)
                )
                assert d == h + 20 + int(a == 16) + int(not mixed and h % 2 == 0)
                assert len({tuple(b[: d + 1]) for w, b in group}) == 1
                sample.append([h, mixed, a, K, d, group])
    assert data["early"][0][1] == 21
    return sample


if __name__ == "__main__":
    emit(run)

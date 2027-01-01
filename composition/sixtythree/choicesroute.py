"""Common charges on optimum transfers even at mixed horizon parity."""

from ..sixtyone.choicesdispatch import Verify, corners, loads, past, route
from ._write import emit


def run():
    base = past(61, "choicesdispatch")
    W = base["base"]
    S = Verify()
    X, Y = [S.sums(corners[k]) for k in (1, 2)]
    j = 34
    gift = W[j]
    assert not X >> gift & 1 and Y >> gift & 1 and X >> 903 & 1

    def best(h):
        e = 2 * ((h - 14) // 2)
        return len(W) + e, 632 + 26 * (31 + e) - (8 if h % 2 else 22)

    def word(h, k, mixed):
        assert k >= h >= 15
        shift = 2 * ((k - 14) // 2)
        if not mixed:
            return W[:35] + [903] * shift + W[35:]
        prefix = W[:35] if h % 2 else W[:34]
        count = h + 20 - len(prefix)
        prefix = prefix + [903] * count
        again = (k - h) - (h % 2 != k % 2)
        assert not again % 2
        # Both opposite changes toggle the same incoming neutral once.
        return (
            prefix
            + [903] * again
            + [gift] * (h % 2 != k % 2)
            + W[35:]
            + [gift] * (1 - k % 2)
        )

    def check(w, k):
        p = loads(route(S, w, 1017), k)
        assert (len(w), sum(p)) == best(k) and max(p) == 26
        return p

    data = []
    for h in (15, 16, 17, 18, 23, 24, 115, 116):
        for mixed in (False, True):
            spans = []
            for k in [h, h + 1, h + 2, h + 33, h + 80] if mixed else [h, h + 2, h + 32]:
                w = word(h, k, mixed)
                p = check(w, k)
                if h == k:
                    W0, P0 = w, p
                agree = next(
                    (i for i, (u, v) in enumerate(zip(w, W0)) if u != v), len(W0)
                )
                paid = next(
                    (i for i, (u, v) in enumerate(zip(p, P0)) if u != v), len(P0)
                )
                if h != k:
                    assert agree == h + 20 + (not mixed and h % 2 == 0)
                    assert paid > agree
                spans.append([k, len(w), sum(p), agree, paid])
            data.append([h, mixed, spans, W0, P0])
    # Cost of using the canonical same-parity installation on two neighbors.
    failures = []
    for h in range(15, 21):
        a, b = [check(word(k, k, False), k) for k in (h, h + 1)]
        diff = next(i for i, row in enumerate(zip(a, b)) if row[0] != row[1])
        failures.append([h, diff, a[diff], b[diff]])
    return {"late": gift, "common": data, "early": failures}


if __name__ == "__main__":
    emit(run)

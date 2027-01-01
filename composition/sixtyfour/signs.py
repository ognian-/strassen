"""Unlabelled matrix loss followed by erasure of one pair coefficient."""

from itertools import combinations, pairwise, product

from ._write import emit


def patterns(w, switched):
    # The first surviving sign can be fixed by simultaneous reversal.
    e = list(combinations(range(len(w) - 1), 2))
    for k in range(len(w)):
        u = w[:k] + w[k + 1 :]
        base = tuple((0, 1, -1)[(u[j] - u[i]) % 3] for i, j in e)
        for g in (1, -1):
            for signs in (
                product((1, -1), repeat=len(w) - 2)
                if switched
                else [[1] * (len(w) - 2)]
            ):
                s = (1, *signs)
                yield (
                    (k, g),
                    tuple(
                        b * g * s[i] * s[j] for (i, j), b in zip(e, base, strict=True)
                    ),
                )


def good(w, switched, anonymous):
    seen = {}
    for task, p in patterns(w, switched):
        for i in range(len(p)):
            key = (0 if anonymous else i, p[:i] + p[i + 1 :])
            if seen.setdefault(key, task) != task:
                return False
    return True


def run():
    data = {}
    for switched, anon in product((False, True), repeat=2):
        tried = 0
        for n in range(6 if switched else 5, 10):
            for t in product(range(3), repeat=n - 2):
                w = (0, 1, *t)
                if any(a == b for a, b in pairwise(w)):
                    continue
                if switched and min(w.count(x) for x in range(3)) < 2:
                    continue
                tried += 1
                if good(w, switched, anon):
                    data[f"{int(switched)}{int(anon)}"] = {"word": w, "tested": tried}
                    break
            else:
                continue
            break
    return data


if __name__ == "__main__":
    emit(run)

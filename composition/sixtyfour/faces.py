"""Two filled squares. Test all low-dimensional residual signatures exactly."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ._write import emit

R = range(5)
Z = (0,) * 5


def add(u, v):
    return tuple(x ^ y for x, y in zip(u, v, strict=True))


def face(pair, x=0):
    i, j = pair
    mask = sum(1 << (x ^ k) for k in (0, 1 << i, 1 << j, (1 << i) ^ (1 << j)))
    return tuple(mask if k in pair else 0 for k in R)


def span(gens):
    out = [Z]
    for g in gens:
        out += [add(w, g) for w in out]
    return out


def cases():
    A = (0, 1)
    for B, disps in [((0, 2), [0, 8, 24]), ((2, 3), [0, 16]), (A, [4, 12, 28])]:
        legal = []
        if A != B:
            for i in set(R) - set(A) - set(B):
                for j, k in combinations([a for a in R if a != i], 2):
                    if all(len({j, k} & set(p)) == 1 for p in (A, B)):
                        legal.append((i, j, k))
        if A == B:
            legal = [(2, j, k) for j in (3, 4) for k in (0, 1)]
        gens = [add(face([j, k]), face([j, k], 1 << i)) for i, j, k in legal]
        for v in [4, 8, 12, 24, 28] if A == B else disps:
            yield (
                str(B[0]) + str(B[1]) + "@" + str(v),
                legal,
                span(gens),
                span([face(A), face(B, v)]),
            )


def run():
    queries = set()
    for _, _, X, Y in cases():
        queries.update(add(x, y) for x in X for y in Y)
    order = sorted(queries)
    data = "\n".join(" ".join(map(str, x)) for x in order)
    with TemporaryDirectory() as d:
        exe = Path(d) / "fibres"
        execute(
            [
                "g++",
                "-std=c++20",
                "-O3",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ],
            check=True,
        )
        lines = check_output([exe], text=True, input=data).splitlines()
    results = dict(zip(order, [list(map(int, t.split())) for t in lines], strict=True))
    out = {}
    for name, L, X, Y in cases():
        holes = []
        for j, x in enumerate(X):
            for i, y in enumerate(Y):
                n, *e = results[add(x, y)]
                if not j and n:
                    # The only simple representatives allowed here are literal filled boundaries.
                    assert i in (1, 2, 3) and (n > 1 or tuple(e) == y)
                    n -= 1
                if n:
                    holes.append([j, i, n, e])
        safe = []
        for k in range(len(X)):
            terms = [tuple(sorted(t)) for l, t in enumerate(L) if k >> l & 1]
            if len(set(terms)) == len(terms) and not any(
                (j & k) == j for j, *_ in holes
            ):
                safe.append(k)
        price = (
            (19 if name.startswith("01") else 20) - max(map(int.bit_count, safe))
            if safe
            else None
        )
        out[name] = {"candidates": L, "best": price, "safe": safe, "blind": holes}
    return out


if __name__ == "__main__":
    emit(run)

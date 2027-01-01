"""Products of conjugate equations on the Fermat fourfold."""

import subprocess
from collections import Counter
from contextlib import contextmanager
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory

from composition.lxii_hodge.ten import first_order
from composition.lxii_hodge.verify import EXC, U, chi, code, parts, types

from ._write import emit


@contextmanager
def compiler():
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "pairs"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++17",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ],
            check=True,
        )
        yield exe


def closure(exe, tests=None):
    exceptional = {w for t in EXC for w in permutations(t)}
    orbits = []
    while exceptional:
        w = min(exceptional)
        o = {tuple(t * x % 33 for x in w) for t in U}
        assert len(o) == 20 and o <= exceptional
        orbits.extend(sorted(o))
        exceptional -= o
    assert len(orbits) == 2880
    if tests is None:
        tests = [a for a in parts(20) if chi(a) == (1, 1, 2, 2, 2)]
    stream = [str(len(tests))] + [" ".join(map(str, x)) for x in tests + orbits]
    a, b, *history = map(
        int,
        subprocess.check_output(
            [exe], input="\n".join(stream) + "\n", text=True
        ).split(),
    )
    assert history[0] == a * 144
    return {"terms": a, "rows": b, "pairs": history}


def dim(S):
    basis = {}
    a = next(iter(S))
    for b in sorted(S):
        v = [(i - j) % 3 for i, j in zip(b, a, strict=True)]
        for k in range(len(v)):
            if v[k] == 0:
                continue
            if k not in basis:
                basis[k] = [(x * v[k]) % 3 for x in v]
                break
            v = [(x - v[k] * y) % 3 for x, y in zip(v, basis[k], strict=True)]
    return len(basis)


def sections():
    weights = {chi(a)[:4] for a in parts(2)}
    all_weights = set(product(range(3), repeat=4))
    bad = (1, 1, 2, 2, 2, 0)
    assert (
        len(weights) == 21
        and {chi(w)[:4] for w in permutations(bad)} == all_weights - weights
    )
    allowed = {code(w) for t in types() for w in permutations(t)}
    terms, solve = first_order(10, allowed)
    masks = Counter()
    for i, b in enumerate(terms):
        masks[chi(b)[:4]] |= 1 << i

    def select(m, r, rows):
        return {
            x
            for x in rows
            if sum(a * b for a, b in zip(m, x, strict=True)) % 3 == r % 3
        }

    incidences = []
    for m in sorted(all_weights):
        if next((x for x in m if x), 0) != 1:
            continue
        for r in range(3):
            s = select(m, r, masks)
            mask = sum(masks[i] for i in s)
            q = select(m, 2 * r, weights)
            incidences.append(
                {
                    "m": m,
                    "r": r,
                    "possible": solve(mask),
                    "weights": len(q),
                    "dimension": dim(q),
                }
            )
    return incidences


def run():
    with compiler() as exe:
        data = closure(exe)
    assert data["pairs"][-1] == 0
    table = sections()
    assert len(table) == 120
    assert sum(bool(s["possible"]) for s in table) == 70
    data["charts"] = table
    data["candidates"] = sum(bool(s["possible"]) and s["dimension"] == 3 for s in table)
    return data


if __name__ == "__main__":
    emit(run)

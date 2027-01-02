"""Last six free coordinates and first-role lifts of a prescribed minimum triple vector."""

from functools import reduce
from operator import xor
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyfive import fresh as f
from ..sixtyfive.fresh_moves import marks
from ..sixtytwo.issued_pairs import read
from ._write import emit


def fixed():
    W = read("fresh_moves", 65)["one"]["result"]["words"]
    O = []
    for w in W:
        new = next(
            (
                v
                for v in f.WORDS[70:]
                if w[0] != "o"
                and f.face(v) == f.face(w)
                and v[1] == w[1]
                and v not in W
                and all(v != b for a, b in O)
            ),
            w,
        )
        O.append((w, new))
    M = [f.mask(a) ^ f.mask(b) for a, b in O]
    active = [j for j, q in enumerate(M) if q]
    basis = f.solve([M[j] for j in active])[1]
    free = [sum(1 << j for i, j in enumerate(active) if q >> i & 1) for q in basis]
    assert len(free) >= 14
    return O, 0, free


def scan(O, y, L, k):
    src = f.SEARCH
    src = src[: src.index("  L inc")] + src[src.index("  U rows") :]
    src = (
        src.replace("sw[17]", f"sw[{k}]")
        .replace("(1<<17)", f"(1<<{k})")
        .replace("old.print();", "")
    )
    N = [
        y,
        *L[:k],
        *(f.mask(w) for pair in O for w in pair),
        *(sum(1 << j for j, v in enumerate(O) if v[b][0] == "o") for b in range(2)),
    ]
    with TemporaryDirectory() as d:
        path = Path(d) / "fresh"
        check_output(
            ["g++", "-x", "c++", "-", "-O3", "-march=native", "-o", path],
            text=True,
            input=src,
        )
        F = list(
            map(
                int,
                check_output(
                    [path],
                    text=True,
                    input="".join(f"{n >> 64} {n % 2**64}\n" for n in N),
                ).split(),
            )
        )
    d = f.assess(f.words(O, y, L, F[3]))
    assert d["distinct"] == F[2]
    return {
        "free": len(L),
        "used": k,
        "full": F[0],
        "pass_all": F[1],
        "choice": F[3],
        "hist": F[5:],
        "winner": f.audit(d),
    }


def run():
    old = read("fresh", 65)
    O, S, y, U = f.setup()
    # Entire residual 6-cube over each of the 11-bit and 17-bit co-leaders.
    rows = []
    for label in ("eleven", "seventeen"):
        for end in ("first", "last"):
            choice = old["table"][label][end]
            W = f.words(O, y, U, choice)
            assert f.assess(W)["distinct"] == old["table"][label]["top"]
            hist = []
            for n in range(64):
                A = f.words(O, y, U, choice + (n << 17))
                d = f.assess(A)
                hist.append(d["distinct"] if d else 0)
            rows.append([choice, hist])
    # Additional eight low coordinates over every setting of the last six.
    L = [*U[17:], *U[:8]]
    seed = old["table"]["seventeen"]["first"]
    z = y ^ reduce(xor, [v for i, v in enumerate(U) if seed >> i & 1], 0)
    a = scan(O, z, L, 14)
    b = scan(*fixed(), 14)
    assert marks(b["winner"]["words"])["t_weight"] == 9
    print(rows, [(d["pass_all"], d["winner"]["distinct"]) for d in [a, b]])
    return {
        "control": rows,
        "gates": f.gates(S),
        "extra": a,
        "minimum": b,
        "reverse": read("fresh_price", 65)["candidates"],
    }


if __name__ == "__main__":
    emit(run)

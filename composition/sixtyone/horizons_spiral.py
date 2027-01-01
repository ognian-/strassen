"""One late exchange, one loss, hidden bit order and hidden association."""

from collections import Counter
from itertools import product

import numpy as np

from ..sixty import horizons_assoc as lx
from .horizons import emit


def samples():
    pairs = (
        lx.old(60, "horizons_assoc")["assoc"]["words"] if hasattr(lx, "old") else None
    )
    if pairs is None:
        from ..fiftynine.addressjets import old

        pairs = old(60, "horizons_assoc")["assoc"]["words"]
    V = np.array(
        [
            [((w >> i) ^ (w >> ((i + 1) % 14))) & 1 for i in range(14)]
            for pair in pairs
            for w in pair
        ],
        int,
    )
    Z = V + 2 * np.roll(V, -1, axis=1) + 4 * np.roll(V, -2, axis=1)
    flip = np.array([i // 4 + i % 4 // 2 * 2 + i % 2 * 4 for i in range(8)])
    L = list(product(range(1, 8), range(1, 14)))
    cases = np.stack(
        [
            np.array([A[r, U, np.roll(U, -k, axis=1)].sum(1) for r, k in L]).T
            for A in lx.table()
            for U in (Z, flip[Z])
        ],
        axis=1,
    )
    return np.repeat(cases[::2], 4, axis=1).reshape(-1, len(L)), np.tile(
        cases[1::2], (1, 4, 1)
    ).reshape(-1, len(L))


def script(X, Y):
    counts = np.count_nonzero(X != Y, axis=1)
    rate = (X != Y).T @ (counts.astype(float) ** -2)
    order = np.argsort(-rate, kind="stable")
    rows = np.argsort(counts, kind="stable")
    return (
        " ".join(map(str, np.stack([X, Y], axis=-1)[rows][:, order].ravel()))
        + "\n"
        + " ".join(map(str, order))
        + "\n"
    )


def terminal(n):
    # Anti-periodic prefix. Reduce exact algebraic integer comparisons at a
    # primitive 2n-th root in a finite field. Nonvanishing suffices.
    sample = np.arange(1 << (n - 1))
    P = 1 - 2 * (sample[:, None] >> np.arange(n) & 1)
    odd = np.arange(1, 2 * n, 2)
    unused = np.ones(len(P), bool)
    bylag = []
    for step in (n // 2, n // 4):
        before = unused.sum()
        for p in (97, 193, 257):
            w = next(i for i in range(1, p) if pow(i, n, p) == p - 1)
            select = np.where(unused)[0]
            E = np.array([pow(w, i, p) for i in range(2 * n)])
            F = P[select] @ E[(np.arange(n)[:, None] * odd) % (2 * n)] % p
            G = np.roll(F, -step // 2, axis=1)
            W = G * F[:, ::-1] % p
            conjugate = F * np.roll(F[:, ::-1], -step // 2, axis=1) % p

            def half(x):
                return np.roll(x, n // 2, axis=1)

            t = (W + half(W)) * (conjugate - half(conjugate)) % p
            u = (W - half(W)) * (conjugate + half(conjugate)) % p
            # For each embedding test all columns against one pivot.
            g = np.argmax((t | u) > 0, axis=1)
            S = np.arange(len(t))
            ok = np.all((t[S, g, None] * u - u[S, g, None] * t) % p == 0, axis=1)
            unused[select[~ok]] = False
        bylag.append([step, int(before - unused.sum())])
    # Exact half-lag tests in Z[X]/(X^n+1), on every unresolved prefix.
    U = P[unused]
    q = np.arange(n)
    a = U * (1 - 2 * (q & 1))

    def corr(a, b):
        Z = []
        for i in range(n):
            t = q - i
            Z.append((a * b[:, t % n] * np.where(t < 0, -1, 1)).sum(axis=1))
        return np.array(Z).T

    D = corr(a, U)
    R = corr(U, a)
    real = np.all(D == R, axis=1)
    imag = np.all(D == -R, axis=1)
    other = sample[unused][~(real | imag)]
    return {
        "n": n,
        "prefixes": len(P),
        "dismissed": bylag,
        "real": int(real.sum()),
        "imaginary": int(imag.sum()),
        "remaining": len(other),
        "examples": other[:8].tolist(),
    }


def unknown_gain(X, Y, choice):
    from fractions import Fraction

    attacks = []
    for i, (u, v) in enumerate(zip(X[:, choice], Y[:, choice], strict=True)):
        ratios = {Fraction(int(b), int(a)) for a in set(u) for b in set(v) if a * b > 0}
        for c in sorted(ratios - {1}):
            a = u * c.numerator
            b = v * c.denominator
            if (a != b).sum() > 5:
                continue
            move = lx.damage(tuple(zip(a.tolist(), b.tolist(), strict=True)))
            if move is None:
                continue
            attacks.append([i, c.numerator, c.denominator, move])
    return attacks


def replay(X, Y, text):
    out = []
    for line in text.splitlines():
        p = tuple(map(int, line.split()))
        k, ok = p[:2]
        out.append([k, p[2 : k + 2]])
    if ok:
        choice = list(p[k + 2 :])
    else:
        choice = [0, 0, 0, 0, 4, 4, 70, 70]
    assert len(choice) == (k if ok else 8)
    diff = Counter()
    for u, v in zip(X[:, choice], Y[:, choice], strict=True):
        assert lx.damage(tuple(zip(map(int, u), map(int, v), strict=True))) is None
        diff[int((u != v).sum())] += 1
    # Return the same directions to the reassociation detector.
    from ..fiftynine.addressjets import old

    pairs = old(60, "horizons_assoc")["assoc"]["words"]
    L, R = lx.table()
    M = L != R
    Z = np.array(
        [
            [((w >> i) ^ (w >> ((i + 1) % 14))) & 1 for i in range(14)]
            for pair in pairs
            for w in pair
        ]
    )
    Z = Z + 2 * np.roll(Z, -1, axis=1) + 4 * np.roll(Z, -2, axis=1)
    flip = np.array([i // 4 + i % 4 // 2 * 2 + i % 2 * 4 for i in range(8)])
    A = []
    for U in (Z, flip[Z]):
        A.append(
            np.stack(
                [
                    M[i // 13 + 1, U, np.roll(U, -1 - i % 13, axis=1)].sum(1)
                    for i in choice
                ],
                axis=1,
            )
        )
    tests = [
        sum(
            any(np.array_equal(a[i], b[i + 1]) for a, b in product(S, repeat=2))
            for i in range(0, len(Z), 2)
        )
        for S in (A[:1], A)
    ]
    faults = unknown_gain(X, Y, choice)
    return {
        "search": out,
        "gain_collisions": len(faults),
        "examples": faults[:6],
        "menu": [[j // 13 + 1, j % 13 + 1] for j in choice],
        "different": sorted(diff.items()),
        "polar": tests,
    }


def census():
    from math import gcd
    from pathlib import Path
    from subprocess import run as invoke
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as d:
        path = Path(d) / "count"
        old = Path(__file__).resolve().parents[1] / "sixty" / "horizons_cyclic.cpp"
        code = (
            old.read_text().split("int main(")[0]
            + """
int main(){
    census C{28,(1u<<28)-1,{}};
    C.run();
}
"""
        )
        invoke(
            [
                "g++",
                "-x",
                "c++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-",
                "-o",
                str(path),
            ],
            input=code,
            text=True,
            check=True,
        )
        a = list(
            map(
                int,
                invoke(
                    [str(path)], text=True, capture_output=True, check=True
                ).stdout.split(),
            )
        )
    assert (
        a[1] == sum(2 ** (gcd(28, i) - (28 // gcd(28, i)) % 2) for i in range(28)) // 28
    )
    return a


def results(text):
    return {
        "hidden": replay(*samples(), text),
        "anti": [terminal(k) for k in (8, 16)],
        "necklaces": census(),
    }


def run():
    from pathlib import Path
    from subprocess import run as invoke
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as d:
        path = Path(d) / "links"
        invoke(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(path),
            ],
            check=True,
        )
        text = invoke(
            [str(path)],
            input=script(*samples()),
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    return results(text)


if __name__ == "__main__":
    emit(run)

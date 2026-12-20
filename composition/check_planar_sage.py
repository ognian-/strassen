"""Independent determinant and finite Smith check. Run with sage "$PWD/composition/check_planar_sage.py"."""

from collections import Counter
from pathlib import Path
import sys

from sage.all import ZZ, matrix

sys.path.insert(0, str(Path(sys.argv[0]).resolve().parents[1]))
from composition import planar_pilot as tl  # noqa: E402


def verify(n):
    rows = tl.centered(tl.loop_rows(n))
    assert all(v % 2 == 0 for row in rows for v in row)
    gram = matrix(ZZ, rows)
    det = abs(gram.det(proof=True))
    v = int(det.valuation(2))
    odd = int(det >> v)
    rank = tl.rank2(tl.binary_rows(rows))
    size = len(rows)
    # Each nonunit in the half-form needs at least one further factor 2.
    # Here these already exhaust the valuation. A single odd prime, when
    # present, must occur in the last invariant factor by divisibility.
    assert v == size + (size - rank) and odd in (1, 3)
    factors = [2] * rank + [4] * (size - rank)
    factors[-1] *= odd
    profile = dict(Counter(factors))
    assert profile == tl.smith(n)
    if n <= 7:
        assert profile == Counter(abs(int(d)) for d in gram.elementary_divisors())
    print(n, v, odd, profile, flush=True)


if __name__ in ("__main__", "sage.all"):
    for size in range(2, 9):
        verify(size)

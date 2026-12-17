"""Three-leg tensors in the repository's row-major Brent convention.

Each factor is a nonempty bit mask. For dimensions (a,b,c) the coefficient
at (i,j,k) is bit (i*b+j)*c+k. A cyclic unfolding keeps the remaining two
indices in cyclic order. No floating point arithmetic is used.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache, reduce
from itertools import product
from math import prod
from operator import xor
from typing import Callable, Iterable, Iterator

Shape = tuple[int, int, int]
Atom = tuple[int, int, int]
Recipe = tuple[Atom, ...]


def indices(bits: int) -> Iterator[int]:
    if type(bits) is not int or bits < 0:
        raise ValueError("expected a nonnegative bit mask")
    while bits:
        low = bits & -bits
        yield low.bit_length() - 1
        bits ^= low


def outer(u: int, v: int, width: int) -> int:
    return sum(v << (width * i) for i in indices(u))


def check_shape(shape: Shape) -> None:
    if len(shape) != 3 or any(type(d) is not int or d < 1 for d in shape):
        raise ValueError("expected three positive dimensions")


def atom_mask(shape: Shape, atom: Atom) -> int:
    check_shape(shape)
    if len(atom) != 3 or any(type(x) is not int or not 0 < x < 1 << d
                             for x, d in zip(atom, shape)):
        raise ValueError("zero or out-of-range factor")
    a, b, c = atom
    return outer(a, outer(b, c, shape[2]), shape[1] * shape[2])


def evaluate(shape: Shape, atoms: Iterable[Atom]) -> int:
    check_shape(shape)
    return reduce(xor, (atom_mask(shape, g) for g in atoms), 0)


def operation(shape: Shape, f: Callable[[int, int], int | None]) -> int:
    """Linear extension of a basis table. None means a zero vector."""
    check_shape(shape)
    a, b, c = shape
    result = 0
    for i, j in product(range(a), range(b)):
        k = f(i, j)
        if k is None:
            continue
        if type(k) is not int or not 0 <= k < c:
            raise ValueError("operation outside output alphabet")
        result |= 1 << ((i * b + j) * c + k)
    return result


def multiply(n: int) -> int:
    if type(n) is not int or n < 1:
        raise ValueError("expected a positive matrix side")
    return operation((n*n,)*3, lambda a, b: (a//n)*n + b % n if a % n == b//n else None)


def unfold(shape: Shape, tensor: int) -> tuple[tuple[int, ...], ...]:
    check_shape(shape)
    if type(tensor) is not int or tensor < 0 or tensor.bit_length() > prod(shape):
        raise ValueError("tensor outside ambient space")
    a, b, c = shape
    rows = ([0]*a, [0]*b, [0]*c)
    for pos in indices(tensor):
        ij, k = divmod(pos, c)
        i, j = divmod(ij, b)
        rows[0][i] |= 1 << (j*c + k)
        rows[1][j] |= 1 << (k*a + i)
        rows[2][k] |= 1 << (i*b + j)
    return tuple(map(tuple, rows))


def basis(rows: Iterable[int]) -> list[int]:
    pivots = {}
    for value in rows:
        if type(value) is not int or value < 0:
            raise ValueError("expected nonnegative rows")
        while value:
            pivot = value.bit_length()
            if pivot not in pivots:
                pivots[pivot] = value
                break
            value ^= pivots[pivot]
    return list(pivots.values())


def span(rows: Iterable[int]) -> list[int]:
    """All combinations indexed by coefficient masks, retaining multiplicity."""
    values = [0]
    for row in rows:
        values += [x ^ row for x in values]
    return values


@lru_cache(maxsize=65536)
def matrix_rank(word: int, width: int) -> int:
    mask = (1 << width) - 1
    return len(basis((word >> i) & mask for i in range(0, word.bit_length(), width)))


@dataclass(frozen=True)
class Profile:
    ranks: tuple[int, ...]
    histograms: tuple[tuple[int, ...], ...]

    def moment(self, power: int = 1) -> tuple[int, ...]:
        return tuple(sum(count * rank**power for rank, count in enumerate(hist))
                     for hist in self.histograms)

    @property
    def lower(self) -> int:
        bounds = list(self.ranks)
        for total, hist in zip(self.moment(), self.histograms):
            half = (sum(hist) + 1) // 2
            bounds.append((total + half - 1) // half)
        return max(bounds)


def profile(shape: Shape, tensor: int) -> Profile:
    """Count all nonzero dual probes, including those contracting to zero."""
    ranks, histograms = [], []
    for m, rows in enumerate(unfold(shape, tensor)):
        b, c = shape[(m+1) % 3], shape[(m+2) % 3]
        independent = basis(rows)
        ranks.append(len(independent))
        multiplicity = 1 << (len(rows) - len(independent))
        hist = [0] * (min(b, c) + 1)
        for word in span(independent):
            hist[matrix_rank(word, c)] += multiplicity
        hist[0] -= 1
        histograms.append(tuple(hist))
    return Profile(tuple(ranks), tuple(histograms))


def split_matrix(word: int, width: int) -> tuple[int, int] | None:
    """Recover the unique nonzero binary factors if all nonempty rows agree."""
    if word < 0 or width <= 0:
        raise ValueError("invalid packed matrix")
    mask = (1 << width) - 1
    u = v = 0
    i = 0
    while word:
        row = word & mask
        if row:
            if v and row != v:
                return None
            v = row
            u |= 1 << i
        word >>= width
        i += 1
    return (u, v) if u else None


def shared_input(inner: tuple[Shape, int], outer_table: tuple[Shape, int]) -> tuple[Shape, int]:
    """Compose g(f(x,y),x) using the explicit basis copy e_i -> e_i tensor e_i.

    This copy is basis dependent. Agreement with repeated use of the input
    on basis states need not extend to arbitrary vectors.
    """
    (a, b, d), f = inner
    (p, q, c), g = outer_table
    if (p, q) != (d, a):
        raise ValueError("unmatched intermediate or shared leg")
    unfold((a, b, d), f)
    unfold((p, q, c), g)
    result = 0
    for bit in indices(f):
        ij, k = divmod(bit, d)
        i = ij // b
        value = (g >> ((k*a+i)*c)) & ((1 << c)-1)
        result ^= value << (ij*c)
    return (a, b, c), result

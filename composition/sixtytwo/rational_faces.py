"""Which monomials must the rational sextic have?"""

from composition.lxii_hodge.verify import parts

from ._write import emit
from .product import closure, compiler


def run():
    with compiler() as exe:
        return sweep(exe)


def sweep(exe):
    terms = list(parts(6))

    def probe(f):
        return closure(exe, [tuple(3 * j for j in v) for v in terms if f(v)])

    return {
        "one": [probe(lambda v, i=i: v[0] <= i) for i in [1, 2, 3, 4, 5]],
        "two": [probe(lambda v, i=i: v[0] + v[1] <= i) for i in [4, 5]],
        "largest": [probe(lambda v, i=i: max(v) <= i) for i in [4, 5]],
        "few": [probe(lambda v, i=i: sum(bool(x) for x in v) <= i) for i in [4, 5]],
        "all": probe(lambda v: True),
    }


if __name__ == "__main__":
    emit(run)

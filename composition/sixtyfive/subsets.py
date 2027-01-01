"""Short exclusion tree for the excess-seven angular experiment."""

from collections import Counter
from itertools import combinations

from ._write import emit

STEPS = """ck aej bgi dfh
bej cgi adfh
fi jk bdh aceg
cj adfh begi
fj ik beh acdg
acj bdi efgh
acj bei dfgh
gk adj bei cfh
gk afj bei cdh"""


def larger(a, b):
    return len(a) <= len(b) and all(
        x <= y for x, y in zip(a, b[-len(a) :], strict=True)
    )


def run():
    steps = iter(STEPS.splitlines())
    leaves = []

    def visit(family):
        if len(family) < 300:
            leaves.append(len(family))
            return
        chosen = next(steps).split()
        assert all(t in family for t in chosen)
        assert sum(len(t) - 1 for t in chosen) == 7
        assert len(set("".join(chosen))) == sum(map(len, chosen))
        for t in chosen:
            visit([s for s in family if not larger(t, s)])

    f = [
        "".join(t)
        for j in range(2, 5)
        for t in combinations("abcdefghijklmn"[: 18 - 2 * j], j)
    ]
    visit(f)
    assert next(steps, None) is None
    return {
        "names_by_degree": dict(Counter(map(len, f))),
        "nodes": STEPS.splitlines(),
        "terminal_upper_bounds": leaves,
    }


if __name__ == "__main__":
    emit(run)

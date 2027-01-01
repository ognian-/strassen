"""LXIII. Gluing two link transfers and testing all marked linear lists at ten."""

import json
import subprocess
from itertools import combinations
from math import comb, gcd, prod
from pathlib import Path
from tempfile import TemporaryDirectory

from ._write import emit


def euler(ambient, degrees):
    dimension = ambient - len(degrees)
    a = [comb(ambient + 1, j) for j in range(dimension + 1)]
    for d in degrees:
        for j in range(1, len(a)):
            a[j] -= d * a[j - 1]
    return a[-1] * prod(degrees)


def smith_image(columns):
    a = gcd(*(x for c in columns for x in c))
    b = gcd(*(v * z - w * y for (v, w), (y, z) in combinations(columns, 2)))
    return a, b // a


def joint():
    chi = [euler(i, d) for (i, d) in ((5, (4,)), (5, (2, 4)), (7, (2, 4)))]
    boundary = chi[0] - 5
    middle = 4 - chi[1]
    total = 6 - chi[2]
    single = 3**6
    joint_rank = 2 * single - boundary
    assert (boundary, middle, total) == (183, 180, 1638)
    assert total == joint_rank + middle + boundary

    # v,p,q,u in the notation of the gluing proof. Divide the orbit sums
    # to recover primitive values on individual oriented vector entries.
    pairing = [
        [0, -64, -64, 64],
        [64, 0, 0, 32],
        [64, 0, 0, 32],
        [-64, -32, -32, 0],
    ]
    blocks = [64, 32, 32, 16]
    assert all(not x % n for row in pairing for x, n in zip(row, blocks, strict=True))
    for rel in ((-1, 1, 1, 2), (0, 1, -1, 0)):
        assert all(
            sum(a * b for a, b in zip(row, rel, strict=True)) == 0 for row in pairing
        )
    atom = [[x // n for x, n in zip(row, blocks, strict=True)] for row in pairing]
    assert atom[1][0] * atom[3][1] - atom[3][0] * atom[1][1] == -1

    V, W, P, Q, U = (2, 2), (2, 0), (1, 0), (1, 0), (0, 1)
    profile = [smith_image(terms) for terms in [(V, W), (V, W, U), (V, P, Q, U)]]
    assert profile == [(2, 2), (1, 2), (1, 1)]
    return {
        "euler": chi,
        "boundary": boundary,
        "middle": middle,
        "total": total,
        "joint": joint_rank,
        "fixed": single - boundary,
        "negative": single,
        "primitive_functionals": atom,
        "joint_saturation_factors": profile,
    }


def lists():
    source = Path(__file__).with_suffix(".cpp")
    with TemporaryDirectory() as work:
        exe = Path(work) / "quartic"
        subprocess.run(
            ["g++", "-std=c++20", "-O1", str(source), "-o", str(exe)], check=True
        )
        return json.loads(subprocess.check_output([exe], text=True))


def fields():
    # The odd cyclic loop in the all-sign exchange visits each edge
    # once. Its incidence orientation must have a linear extension.
    from itertools import permutations

    cycle = [3, 6, 12, 24, 17]
    orders = []
    for word in range(1, 31):
        for order in permutations(range(5)):
            m = word
            for i in order:
                if not (m >> i & 1) or m >> ((i + 1) % 5) & 1:
                    break
                m ^= cycle[i]
            else:
                assert m == word
                orders.append(order)
                break
        else:
            raise AssertionError("order missing")
    toggles = []
    for parity, minimum in [(0, 2), (0, 0), (1, 0)]:
        allowed = {
            u
            for u in range(32)
            if u.bit_count() % 2 == parity and u.bit_count() >= minimum
        }
        reached = {u for u in allowed if u & 3 == 0}
        counts = [len(reached)]
        while reached != allowed:
            reached |= {
                u ^ e
                for e in cycle
                for u in reached
                if (u & e) in (0, e) and u ^ e in allowed
            }
            assert len(reached) > counts[-1]
            counts.append(len(reached))
        toggles.append(counts)
    return {
        "nontrivial_orders": len(orders),
        "closures": toggles,
        "ranks": [1107 - comb(8, 4) - (2**7 - 1), 1107 - comb(8, 4) - 1, 1107],
    }


def panel():
    from ..sixtytwo.quartic import cone_rank

    fixed = [(0, 1, t) for t in range(3)] + [
        (i, j, 0) for i, j in [(0, 2), (0, 3), (0, 4), (0, 5), (1, 2), (1, 3), (2, 3)]
    ]
    scores = [cone_rank(fixed)] + [cone_rank(fixed + [(1, 4, t)]) for t in range(4)]
    assert scores[2] == 1107
    return {"fixed": fixed, "extra": (1, 4), "lower_at_17": scores}


def run():
    return {"glue": joint(), "fields": fields(), "panel": panel(), "lists": lists()}


if __name__ == "__main__":
    emit(run)

"""Cyclic action, Betti integral indices and the cost of the missing signed family."""

import argparse
import json
from math import prod
from pathlib import Path

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from .scroll_field import MOD, K, X, galois
from .scroll_surface import HERE


def mult(z):
    M = []
    for j in range(20):
        w = z * X**j
        assert w.d == 1
        M.append([*w.n, *([0] * (20 - len(w.n)))])
    return Matrix(M).T


def smith(M):
    return [int(abs(a)) for a in smith_normal_form(M, domain=ZZ).diagonal()]


def run():
    data = json.loads((HERE / "scroll_normal.json").read_text())
    a, b = [K(*d["u"]) for d in data["families"]]
    g = data["families"][0]["gram"]
    cross = data["cross"]
    A = Matrix(20, 20, lambda i, j: g[(i - j) % 33])
    H = Matrix(20, 20, lambda i, j: cross[(i - j) % 33])
    assert A.det() == 11**2 * 3**10
    B = mult(3 * b / a)
    assert A * B == H * 3
    assert B.T * A * B == 9 * A
    assert mult(galois(a, 16) / a).det() == 1
    assert (X**33 - 1) == 0
    delta = sum(i * c * X ** (i - 1) for i, c in enumerate(MOD) if i)
    assert mult(delta).det() == 11**18 * 3**10
    q = smith(B.row_join(3 * Matrix.eye(20)))
    index = 3**20 // prod(q)
    A1 = mult(delta * a)
    A2 = mult(delta * b)
    both = A1.row_join(A2)
    assert prod(smith(A1)) // prod(smith(both)) == index
    # Compute the form in the Pham dual basis and test compatibility.
    E = A1.inv()
    M = E.T * A * E * 33**4
    assert all(x.is_Integer for x in M)
    assert A2.T * M * A2 == 33**4 * A
    return {
        "gram_cubic": smith(A),
        "gain_second": index,
        "form_fermat": smith(M),
        "det_fermat": int(M.det()),
        "delta": delta,
        "first_in_dual": smith(A1),
        "second_in_dual": smith(A2),
        "joint_in_dual": smith(both),
        "index_fermat": prod(smith(both)),
        "reciprocal_norm": int(mult(1 / a).det()),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(
        json.dumps(run(), default=K.packet, separators=(",", ":")) + "\n"
    )

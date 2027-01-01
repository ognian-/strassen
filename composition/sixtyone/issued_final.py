"""Can an issued twelfth still extend to a whole outer stock at higher prices?"""

import argparse
import ctypes
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from .issued_full import constraints, image, panel, sphere


def run():
    W = json.loads(Path("artifacts/campaign61/issued_twelve.json").read_text())[
        "prefix"
    ]
    adj, _, _, _, _, _, wires, cyc, z = sphere()
    _, K, _ = constraints(adj, z, cyc, wires, W)
    obligations = set()
    for P in K:
        D = [0]
        for x in P.values():
            D.extend([t ^ x for t in D])
        obligations.update(D[1:])
    # Choose the last coordinate first by its burden on remaining nonzero classes.
    V = sorted(obligations)
    unit = [sum((q >> j & 1) << i for i, q in enumerate(V)) for j in range(71)]
    choices = [(x, 1 << i) for i, x in enumerate(unit)]
    choices.extend(
        (x ^ y, (1 << i) ^ (1 << j))
        for i, x in enumerate(unit)
        for j, y in enumerate(unit[:i])
    )
    forms = []
    budget = []
    alive = (1 << len(V)) - 1
    while alive:
        w, x, y = min((u.bit_count(), u, v) for t, v in choices if (u := t & alive))
        alive ^= x
        forms.append(y)
        budget.append(w)
    forms.reverse()
    a = []
    for old in V:
        q = sum(((old & t).bit_count() % 2) << j for j, t in enumerate(forms))
        k = q.bit_length() - 1
        w = q ^ (1 << k)
        a.extend([k, w & ((1 << 64) - 1), w >> 64])
    data = (ctypes.c_ulonglong * len(a))(*a)
    out = (ctypes.c_int * 72)()
    history = []
    with TemporaryDirectory(prefix="issued_final_") as folder:
        path = Path(folder) / "find.so"
        subprocess.run(
            [
                "g++",
                "-shared",
                "-fPIC",
                "-O3",
                "-o",
                str(path),
                str(Path(__file__).with_suffix(".cpp")),
            ],
            check=True,
        )
        code = ctypes.CDLL(str(path))
        for seed in range(617, 620):
            reached = code.run(data, len(obligations), out, 70000, seed)
            history.append([seed, reached, out[71]])
            if reached == 71:
                vec = [
                    image(sum(((t >> j) & 1) << i for i, t in enumerate(forms)), out)
                    for j in range(71)
                ]
                assert all(image(q, vec) for q in obligations)
                return {
                    "burdens": budget,
                    "history": history,
                    "result": panel(W, bottom=vec),
                }
    return {"burdens": budget, "history": history}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")

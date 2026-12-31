"""Rebuild the signed payload for each chosen three-date placement."""

import argparse
import json
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour._pascalstates import body, check, native, variants
from ..fiftyfour.pascaldata import unpack
from ..fiftynine import sharedlengths as ref
from ..fortyseven.common import past


def run(dates):
    data = past(54, "pascaldata")
    old = past(59, "sharedlengths")
    pairs = list(combinations(old["widths"], 2))
    plans = [w["plan"] for w in dates["witnesses"]]
    committed = [sorted({p[j] for p in plans}) for j in range(12)]
    requests = []
    for (_, _, count, source, _), indices in zip(data, committed, strict=True):
        requests.append(f"{count} {len(indices)} 1")
        requests.append(
            " ".join(
                map(str, np.frombuffer(bytes.fromhex(source), dtype="<i2").tolist())
            )
        )
        requests.extend(f"{pairs[i][0]} {pairs[i][1]}" for i in indices)
    issued = []
    with TemporaryDirectory() as d:
        folder = Path(d)
        exe = folder / "witness"
        src = Path(ref.__file__).with_name("_sharedlengths.cpp")
        check_call(["g++", "-std=c++20", "-O3", "-o", exe, src])
        words = iter(
            check_output(
                [exe], input="\n".join(requests) + "\n", text=True
            ).splitlines()
        )
        fn = native(folder)
        for j, (_, _, X) in enumerate(unpack(data)):
            orders = (
                np.array([len(X)], dtype=np.int32),
                np.arange(len(X), dtype=np.uint16),
            )
            for i in committed[j]:
                a, b = pairs[i]
                z, *cuts = map(int, next(words).split())
                assert z == old["grid"][i][j]
                W = [cuts[k : k + 5] for k in range(0, len(cuts), 5)]
                states = [r[1] for r in W]
                layout = a, b, z, [[h, u, v, k] for h, _, u, v, k in W]
                blob = variants(
                    body(X, states, layout), layout, states, "select", pin=True
                )
                recovered, ledger, flags = check(fn, blob, 0, orders)
                assert len(blob) == z and np.array_equal(
                    recovered, np.asarray(X)[:, :2]
                )
                assert flags == sum(
                    1 << l for l, (h, *_) in enumerate(W[:-1]) if h == b
                )
                issued.append(
                    [j, i, a, b, z, sha256(blob).hexdigest(), W, ledger.tolist()]
                )
        assert next(words, None) is None
    price = {
        (j, i): (z, sum(r[1] for r in ledger)) for j, i, _, _, z, _, _, ledger in issued
    }
    totals = [
        [sum(price[j, i][k] for j, i in enumerate(p)) for k in (0, 1)] for p in plans
    ]
    return {"body": issued, "totals": totals}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    file = parser.parse_args().out
    table = json.loads(file.with_name("renewdates.json").read_text())
    file.write_text(json.dumps(run(table), separators=(",", ":")) + "\n")

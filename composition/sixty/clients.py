"""Extend the six-support census to eight, keeping the partial graft a selection."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from ..fiftynine._supports import HIDE, ORDER, OUT, graft, load

FILES = (*ORDER, "qb", "qbalt")
SPECIAL = HIDE | {graft.QSTEP}
BASE = OUT.parents[1] / "campaign60" / "clients.json"


def census(folder):
    old = load(OUT / "supports.json")
    known = {k: v["tsv_sha256"] for k, v in old["files"].items()}
    known["qb"] = load(OUT / "exports.json")["inputs"]["qb"]["tsv_sha256"]
    patterns = {}
    digests = {}
    totals = []
    for i, k in enumerate(FILES):
        digest = hashlib.sha256()
        count = 0
        with (folder / (k + (".keep" if k == "qbalt" else ".tsv"))).open(
            "rb"
        ) as stream:
            for data in stream:
                digest.update(data)
                name = data.split(b"\t", 3)[2].rstrip(b"\n")
                value = patterns.get(name, 0)
                assert not value >> i
                patterns[name] = value + (1 << i)
                count += 1
        digests[k] = digest.hexdigest()
        if k in known:
            assert known[k] == digests[k]
        totals.append(count)
    witness = {}
    for name in sorted(patterns):
        v = patterns[name]
        if name.decode() in SPECIAL:
            continue
        row = witness.setdefault(str(v), [0, []])
        row[0] += 1
        if row[0] <= 8:
            row[1].append(name.decode())
    back = Counter()
    for name, m in patterns.items():
        if m & 63 and name.decode() not in HIDE:
            back[str(m & 63)] += 1
    assert dict(back) == {k: n for k, (n, _) in old["other"].items()}
    return {
        "files": FILES,
        "counts": totals,
        "sha256": digests,
        "special": {k: patterns[k.encode()] for k in sorted(SPECIAL)},
        "columns": witness,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--source", type=Path, required=True)
    args = cli.parse_args()
    args.out.write_text(
        json.dumps(census(args.source), sort_keys=True, indent=2) + "\n"
    )

"""Verify the LVI receipt and the completion of its eight missing repetitions."""

import argparse
import json
from pathlib import Path

from ..fiftysix import _repeat as old
from .calibrate import PHYSICAL


def received(fresh=None):
    prior = old.verify()
    saved = PHYSICAL / "completion.json"
    single = prior["single"]
    if fresh is None:
        data = json.loads(saved.read_text())
        extra, pace = data["records"], data["pacing"]
    else:
        extra = {}
        for n in single:
            for tag in [n + ".a", n + ".b"] if n == "menuclock" else [n]:
                old.require(
                    (fresh / (tag + ".json")).read_bytes()
                    == (old.ARCHIVE / (n + ".json")).read_bytes(),
                    f"mismatch on {tag}",
                )
                t = json.loads((fresh / (tag + ".time")).read_text())
                if n == "menuclock":
                    old.require(
                        t == json.loads((PHYSICAL / (tag + ".json")).read_text()),
                        "wrong menu",
                    )
                else:
                    extra[n] = t
        pace = json.loads((fresh / "exact.pace").read_text())
    old.require(pace["exit"] == 0 and len(pace["affinity"]) == 1, "affinity")
    old.require(set(extra) == set(single) - {"menuclock"}, "inventory")
    A = json.loads((old.VERIFY / "a.json").read_text())
    for n, t in extra.items():
        old.require(old.shape(t) == old.shape(A[n]) and t != A[n] and t["total"] > 0, n)
    menus = [
        old.actual(
            "menuclock", json.loads((PHYSICAL / f"menuclock.{k}.json").read_text())
        )
        for k in "ab"
    ]
    old.require(len(set(menus + prior["physical"]["menuclock"])) == 3, "menu reuse")
    result = {
        "original": prior["archive"],
        "combined_coverage": prior["bytewise"] + len(single),
        "repeated_unchanged": old.digest(
            {n: (old.ARCHIVE / f"{n}.json").read_bytes() for n in single}
        ),
        "menu": menus,
        "records": extra,
        "pacing": pace,
    }
    if fresh is not None:
        saved.write_bytes(old.canonical(result))
    else:
        old.require(saved.read_bytes() == old.canonical(result), "LVI completion")
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--collect", type=Path)
    print(json.dumps(received(ap.parse_args().collect), indent=2))

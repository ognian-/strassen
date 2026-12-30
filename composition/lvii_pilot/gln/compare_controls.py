"""Sensitivity checks for compare.cpp. The tiny records test syntax only."""

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path


def fixture(change=None):
    """Renumber names, levels and expression IDs between exports, even in controls."""
    alt = change is not None
    rows = [{"meta": {"format": {"version": "3.1.0"}}}]
    strings = ["u", "v", "T", "S", "sorryAx", "read", "y" if alt else "x"]
    if alt:
        strings = ["unused"] + list(reversed(strings))
    names = {s: i for i, s in enumerate(strings, 1)}
    for s, i in names.items():
        rows.append({"in": i, "str": {"pre": 0, "str": s}})
    n = len(strings) + 1
    rows.append({"in": n, "num": {"pre": names["read"], "i": 7 + (change == "number")}})
    l = 1 + alt
    if alt:
        rows.append({"il": 1, "succ": 0})
    rows.extend(
        [
            {"il": l, "param": names["u"]},
            {"il": l + 1, "param": names["v"]},
            {"il": l + 2, "imax" if change == "level" else "max": [l, l + 1]},
        ]
    )
    i = 0

    def node(k, d):
        nonlocal i
        rows.append({"ie": i, k: d})
        i += 1
        return i - 1

    if alt:
        node("sort", 0)
    x = node("bvar", int(change == "deBruijn"))
    ty = node("sort", l + 2)
    y = names["y" if alt else "x"]
    u = node(
        "proj",
        {
            "idx": int(change == "field"),
            "typeName": names["S" if change == "projection" else "T"],
            "struct": x,
        },
    )
    ty = node(
        "lam" if change == "quantifier" else "forallE",
        {
            "name": y,
            "type": ty,
            "body": u,
            "binderInfo": "implicit" if change == "binder" else "default",
        },
    )
    ax = node(
        "const",
        {
            "name": names["S" if change == "constant" else "sorryAx"],
            "us": [l + 1, l] if change == "levels" else [l, l + 1],
        },
    )
    nat = node(
        "strVal" if change == "kind" else "natVal", "90" if change == "literal" else "9"
    )
    text = node("strVal", "a" if change == "text" else "a\0")
    f = node("app", {"fn": ax, "arg": text})
    body = node(
        "letE",
        {"type": nat, "name": y, "value": f, "body": nat, "nondep": change == "nondep"},
    )
    params = [names["u"], names["v"]]
    if change == "parameters":
        params.reverse()
    rows.append(
        {
            "def" if change == "tag" else "thm": {
                "name": n,
                "levelParams": params,
                "type": ty,
                "value": body,
                "all": [n],
            }
        }
    )
    return b"".join(json.dumps(r).encode() + b"\n" for r in rows)


def check(program, sample=None):
    flags = {
        "type": ["level", "field", "projection", "deBruijn", "quantifier", "binder"],
        "value": ["constant", "levels", "kind", "literal", "text", "nondep"],
        "tag": ["tag"],
        "params": ["parameters"],
        "missing": ["number"],
        "equal": ["rename"],
    }
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "test.ndjson"
        path.write_bytes(fixture())
        for field, variants in flags.items():
            for kind in variants:
                res = subprocess.check_output([program, path], input=fixture(kind))
                tag = "def" if field == "tag" else "thm"
                a, b, c = (
                    "0" if field == key else "1" for key in ("params", "type", "value")
                )
                if field == "missing":
                    tag, a, b, c = "absent", "0", "0", "-"
                assert res.decode().strip().split("\t") == [
                    "read.#7",
                    "thm",
                    tag,
                    a,
                    b,
                    c,
                    "0",
                    "1",
                ], (field, kind, res)
        bad = fixture().replace(b'"ie": 0', b'"ie": 100')
        invalid = subprocess.run(
            [program, path], input=bad, capture_output=True, check=False
        )
        assert invalid.returncode == 1 and b"ID order" in invalid.stderr
    result = {"variants": flags, "invalid_order_rejected": True}
    if sample:
        with sample.open("rb") as s:
            raw = subprocess.check_output([program, sample], stdin=s)
        counts = {"types": 0, "bodies": 0, "admitted": 0}
        for row in raw.decode().splitlines():
            _, a, b, u, t, v, x, y = row.split("\t")
            assert a == b and u == t == "1" and v in ("1", "-")
            counts["types"] += 1
            counts["bodies"] += v == "1"
            counts["admitted"] += int(x) + int(y)
        result["sample"] = {
            "sha256": hashlib.sha256(sample.read_bytes()).hexdigest(),
            **counts,
        }
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("program", type=Path)
    cli.add_argument("sample", type=Path, nargs="?")
    args = cli.parse_args()
    print(
        json.dumps(check(args.program.resolve(), args.sample), sort_keys=True, indent=2)
    )

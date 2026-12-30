"""Compact safe declarations in a lean4export 3.1 slice for replay into Lean.

The slice has already been selected by names missing in the target environment.
Only this fixed grammar of data crosses into Replay.lean. That module submits
every imported declaration (including proofs) to the kernel. A fresh export
and a second type and proof comparison check the round trip independently.
"""

import argparse
import hashlib
import json
import mmap
import sys
from array import array
from collections import Counter
from functools import lru_cache
from pathlib import Path

BINDERS = ("default", "implicit", "strictImplicit", "instImplicit")


def encode(path, binary):
    # Unsigned little-endian words. Strings have a byte count and zero padding.
    words = array("I")
    if words.itemsize != 4 or sys.byteorder != "little":
        raise RuntimeError("requires little-endian 32-bit unsigned int")
    push = words.extend
    stats = Counter()
    off = 0
    offset = array("Q", [0])
    count, il, ie = 0, 1, 0

    def string(s):
        data = s.encode("utf-8")
        words.append(len(data))
        words.frombytes(data + bytes(-len(data) % 4))

    with (
        path.open("rb") as f,
        mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data,
    ):

        @lru_cache(None)
        def name(i):
            nonlocal count
            if i == 0:
                return 0
            k = offset[i]
            raw = json.loads(data[k : data.find(b"\n", k)])
            assert raw.pop("in") == i
            ((t, x),) = raw.items()
            parent = name(x["pre"])
            if t == "str":
                push((0, parent))
                string(x["str"])
            else:
                assert t == "num"
                push((1, parent, x["i"]))
            count += 1
            return count

        def expr(t, x):
            if t == "app":
                push((6, x["fn"], x["arg"]))
            elif t == "const":
                push((7, name(x["name"]), len(x["us"]), *x["us"]))
            elif t == "bvar":
                push((8, x))
            elif t == "sort":
                push((9, x))
            elif t in {"lam", "forallE"}:
                push(
                    (
                        10 if t == "lam" else 11,
                        name(x["name"]),
                        x["type"],
                        x["body"],
                        BINDERS.index(x["binderInfo"]),
                    )
                )
            elif t == "letE":
                push(
                    (
                        12,
                        name(x["name"]),
                        x["type"],
                        x["value"],
                        x["body"],
                        x["nondep"],
                    )
                )
            elif t == "proj":
                push((13, name(x["typeName"]), x["idx"], x["struct"]))
            else:
                assert t in ("natVal", "strVal") and isinstance(x, str)
                words.append(14 if t == "natVal" else 15)
                string(x)

        def declaration(t, x):
            if t == "inductive":
                # Only simple, non-nested inductives occur here. Rebuild the
                # eliminator in the kernel and check it on the new export.
                (a,) = x["types"]
                assert all(not m["isUnsafe"] for group in x.values() for m in group)
                assert a["numNested"] == 0 and a["all"] == [a["name"]]
                assert a["ctors"] == [k["name"] for k in x["ctors"]]
                assert all(
                    i == k["cidx"] and k["induct"] == a["name"]
                    for i, k in enumerate(x["ctors"])
                )
                params = list(map(name, a["levelParams"]))
                ctors = [w for k in x["ctors"] for w in (name(k["name"]), k["type"])]
                push(
                    (
                        16,
                        name(a["name"]),
                        a["type"],
                        a["numParams"],
                        len(params),
                        *params,
                        len(x["ctors"]),
                        *ctors,
                    )
                )
                return
            assert t in {"thm", "def", "opaque"}, t
            assert x.get("safety", "safe") == "safe" and not x.get("isUnsafe")
            hint = x.get("hints", "opaque")
            h = (
                0
                if hint == "opaque"
                else 1
                if hint == "abbrev"
                else hint["regular"] + 2
            )
            params = list(map(name, x["levelParams"]))
            block = list(map(name, x["all"]))
            push(
                (
                    {"thm": 17, "def": 18, "opaque": 19}[t],
                    name(x["name"]),
                    x["type"],
                    x["value"],
                    h,
                    len(params),
                    *params,
                    len(block),
                    *block,
                )
            )

        for line in f:
            if line.startswith(b'{"in":'):
                offset.append(off)
                off += len(line)
                continue
            d = json.loads(line)
            if "ie" in d:
                assert d.pop("ie") == ie
                ((tag, val),) = d.items()
                expr(tag, val)
                ie += 1
            elif "il" in d:
                assert d.pop("il") == il
                ((tag, val),) = d.items()
                if tag == "param":
                    push((2, name(val)))
                elif tag == "succ":
                    push((3, val))
                else:
                    assert tag in ("max", "imax") and len(val) == 2
                    push((4 if tag == "max" else 5, *val))
                il += 1
            elif "in" in d:
                assert d["in"] == len(offset)
                offset.append(off)
                tag = "in"
            elif "meta" in d:
                assert not off and d["meta"]["format"]["version"] == "3.1.0"
                tag = "meta"
            else:
                ((tag, val),) = d.items()
                declaration(tag, val)
            off += len(line)
            stats[tag] += 1
        name.cache_clear()
    assert off == path.stat().st_size
    with binary.open("wb") as target:
        words.tofile(target)
    return {
        "tags": dict(stats),
        "bytes": len(words) * 4,
        "expressions": ie,
        "levels": il,
        "names": count,
        "sha256": hashlib.sha256(words).hexdigest(),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("slice", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error("assertions required")
    print(json.dumps(encode(args.slice, args.output), indent=2, sort_keys=True))

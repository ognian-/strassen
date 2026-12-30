"""Produce a structural witness and test conversion by two identity functions.

Run on the two small *diagnostic* slices. Only the exact public types are
transported. No candidate or challenge proof body is used in the functions.
An independent checker must check each function against the selected base.
See verification.md for the separation between data and checked proofs.
"""

import argparse
import hashlib
import json
import mmap
import re
import sys
from array import array
from functools import lru_cache
from pathlib import Path

from .trace_export import configure
from .type_alignment import read_match


def escaped(s):
    if isinstance(s, int):
        return "#" + str(s)
    return "".join(
        {"\n": "\\n", "\t": "\\t", "\r": "\\r", "\0": "\\0"}.get(
            c, "\\" + c if c in ".#\\" else c
        )
        for c in s
    )


def show(parts):
    return ".".join(map(escaped, parts))


def level(d, name, levels):
    ((tag, x),) = d.items()
    if tag == "param":
        return tag, name(x)
    if tag == "succ":
        return tag, levels[x]
    assert tag in {"max", "imax"} and len(x) == 2
    return (tag, *(levels[i] for i in x))


def one_expr(d, name, levels, expr):
    ((k, x),) = d.items()
    if k == "const":
        assert set(x) == {"name", "us"}
        return k, name(x["name"]), tuple(levels[i] for i in x["us"])
    if k == "sort":
        return k, levels[x]
    if k in {"natVal", "strVal", "bvar"}:
        return k, x
    if k in {"lam", "forallE"}:
        assert set(x) == {"name", "type", "body", "binderInfo"}
        return k, x["binderInfo"], expr[x["type"]], expr[x["body"]]
    if k == "app":
        assert set(x) == {"arg", "fn"}
        return k, expr[x["fn"]], expr[x["arg"]]
    if k == "proj":
        assert set(x) == {"idx", "struct", "typeName"}
        return k, name(x["typeName"]), x["idx"], expr[x["struct"]]
    assert k == "letE" and set(x) == {"name", "type", "nondep", "value", "body"}
    return k, x["nondep"], *(expr[x[t]] for t in ("type", "value", "body"))


class Trees:
    def __init__(self):
        # Equality here is exact interning. Alpha names are ignored, as in compare.cpp.
        self.ids = {}
        self.nodes = []

    def node(self, x):
        i = self.ids.setdefault(x, len(self.nodes))
        if i == len(self.nodes):
            self.nodes.append(x)
        return i

    def head(self, i):
        z = self.nodes[i]
        arity = 0
        while z[0] == "app":
            arity += 1
            z = self.nodes[z[1]]
        k = z[0]
        if k == "const":
            label = show(z[1])
        elif k == "proj":
            label = show(z[1]) + f".{z[2]}"
        elif k in {"bvar", "strVal", "natVal"}:
            label = k + " " + str(z[1])[:110]
        elif k in {"forallE", "lam", "letE"}:
            label = k + " " + str(z[1])
        else:
            label = str(z)
        return label + (f" /{arity}" if arity else "")

    def changes(self, i, j):
        """One shortest context per pair of distinct subexpressions (DAG)."""
        work = [(i, j, "", "")]
        seen = set()
        out = []
        for a, b, path, context in work:
            if a == b or (a, b) in seen:
                continue
            seen.add((a, b))
            left, right = self.nodes[a], self.nodes[b]
            h = left[0]
            sub = {
                "app": "fa",
                "lam": "tb",
                "forallE": "tb",
                "letE": "tvb",
                "proj": "s",
            }.get(h)
            if sub and left[: -len(sub)] == right[: -len(sub)]:
                if h == "app":
                    context = self.head(a)
                for k, x, y in zip(
                    sub, left[-len(sub) :], right[-len(sub) :], strict=True
                ):
                    work.append((x, y, path + k, context))
            else:
                r = {
                    "context": context,
                    "path": path,
                    "left": self.head(a),
                    "right": self.head(b),
                }
                if h == right[0] == "const" and left[1] == right[1]:
                    r.update(left_levels=left[2], right_levels=right[2])
                out.append(r)
        return out

    def read(self, path):
        table = {}
        expr = []
        levels = [("zero",)]
        offsets = array("Q", [0])
        with (
            path.open("rb") as f,
            mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data,
        ):

            @lru_cache(None)
            def name(i):
                if not i:
                    return ()
                n = offsets[i]
                part = json.loads(data[n : data.find(b"\n", n)])
                assert part.pop("in") == i
                ((tag, x),) = part.items()
                assert tag in {"str", "num"}
                return name(x["pre"]) + (x["str" if tag == "str" else "i"],)

            def declaration(z):
                n = show(name(z["name"]))
                assert n not in table
                table[n] = (
                    tuple(name(i) for i in z["levelParams"]),
                    expr[z["type"]],
                    expr[z["value"]] if "value" in z else None,
                )

            off = 0
            for line in f:
                # The files have millions of names. Resolve just the ones used,
                # checking the numeric ID of every name that is dereferenced.
                if line.startswith(b'{"in":'):
                    offsets.append(off)
                else:
                    d = json.loads(line)
                    if "ie" in d:
                        assert d.pop("ie") == len(expr)
                        expr.append(self.node(one_expr(d, name, levels, expr)))
                    elif "il" in d:
                        assert d.pop("il") == len(levels)
                        levels.append(level(d, name, levels))
                    elif "in" in d:
                        assert d["in"] == len(offsets)
                        offsets.append(off)
                    elif "meta" in d:
                        assert not off and d["meta"]["format"]["version"] == "3.1.0"
                    elif "inductive" in d:
                        for member in ("types", "ctors", "recs"):
                            for z in d["inductive"][member]:
                                declaration(z)
                    else:
                        ((k, z),) = d.items()
                        assert k in {"thm", "def", "opaque", "axiom", "quot"}
                        declaration(z)
                off += len(line)
            name(len(offsets) - 1)
            name.cache_clear()
        return table


def compare(trees, a, b, matches, public):
    discrepancies = {}
    assert a.keys() == b.keys()
    for n, (params, ty, v) in a.items():
        p, t, w = b[n]
        r = matches[n]
        assert (r.params == "1") == (params == p), n
        assert (r.typ == "1") == (ty == t), n
        assert (r.val == "1" or r.val == "-") == (v == w), n
        out = {}
        if params != p:
            out["universes"] = [params, p]
        if ty != t:
            out["type"] = trees.changes(ty, t)
            assert out["type"]
        if v != w and r.value_hole != "1":
            out["value"] = trees.changes(v, w)
            assert out["value"]
        if out:
            discrepancies[n] = out
    assert {n for n in public if n in discrepancies} == {
        "Results.hasse_weil_smooth_proper",
        "Results.riemannForMotives",
        "Results.automorphyOfMotives",
    }
    return discrepancies


def last_ids(file):
    # Numerical expression, level and name IDs are dense in these exports.
    # A quoted string occurring in a term cannot match a raw unescaped key.
    with (
        file.open("rb") as f,
        mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data,
    ):
        assert data[-1:] == b"\n"

        def last(k):
            key = b'"' + k + b'":'
            idx = data.rfind(key)
            assert idx >= 0
            return int(re.match(rb"\d+", data[idx + len(key) : idx + len(key) + 16])[0])

        return last(b"in"), last(b"il"), last(b"ie")


class Writer:
    """Append an identity on each pair of types to a base with the required names."""

    def __init__(self, base, constants, trees, f):
        self.n, self.l, self.e = last_ids(base)
        self.names = {}
        for line in constants.open():
            i, _, n, *_ = line.rstrip("\n").split("\t")
            assert 0 < int(i) <= self.n and n not in self.names
            self.names[n] = int(i)
        self.trees = trees
        self.ls = {("zero",): 0}
        self.es = {}
        self.f = f
        self.used = set()
        self.proofs = []
        self.before = (self.n, self.l, self.e)

    def send(self, d):
        self.f.write(
            json.dumps(
                d, ensure_ascii=False, separators=(",", ":"), sort_keys=True
            ).encode()
            + b"\n"
        )

    def lv(self, z):
        if z not in self.ls:
            k, *v = z
            assert k in {"succ", "max", "imax"}
            x = [self.lv(t) for t in v]
            self.l += 1
            self.send({"il": self.l, k: x[0] if k == "succ" else x})
            self.ls[z] = self.l
        return self.ls[z]

    def decl(self, n):
        s = show(n)
        self.used.add(s)
        return self.names[s]

    def add(self, k, x):
        self.e += 1
        self.send({"ie": self.e, k: x})
        return self.e

    def exp(self, i):
        if i not in self.es:
            k, *v = self.trees.nodes[i]
            if k == "const":
                x = {"name": self.decl(v[0]), "us": [self.lv(t) for t in v[1]]}
            elif k == "sort":
                x = self.lv(v[0])
            elif k in {"natVal", "strVal", "bvar"}:
                x = v[0]
            elif k in {"lam", "forallE"}:
                x = {
                    "name": 0,
                    "binderInfo": v[0],
                    "type": self.exp(v[1]),
                    "body": self.exp(v[2]),
                }
            elif k == "app":
                x = {"fn": self.exp(v[0]), "arg": self.exp(v[1])}
            elif k == "proj":
                x = {"typeName": self.decl(v[0]), "idx": v[1], "struct": self.exp(v[2])}
            else:
                assert k == "letE"
                x = {
                    "name": 0,
                    "nondep": v[0],
                    "type": self.exp(v[1]),
                    "value": self.exp(v[2]),
                    "body": self.exp(v[3]),
                }
            self.es[i] = self.add(k, x)
        return self.es[i]

    def identity(self, label, dom, cod):
        """For closed types, making the nondependent arrow needs no de Bruijn shift."""
        assert (
            label not in self.names
            and label not in self.proofs
            and label.isidentifier()
        )
        self.n += 1
        self.send({"in": self.n, "str": {"pre": 0, "str": label}})
        args = {"name": 0, "binderInfo": "default", "type": dom}
        typ = self.add("forallE", dict(args, body=cod))
        val = self.add("lam", dict(args, body=self.add("bvar", 0)))
        self.send(
            {
                "thm": {
                    "all": [self.n],
                    "name": self.n,
                    "levelParams": [],
                    "type": typ,
                    "value": val,
                }
            }
        )
        self.proofs.append(label)

    def run(self, a, b, public, bad=False):
        for j, n in enumerate(public, 1):
            assert not a[n][0] and not b[n][0]
            x, y = self.exp(a[n][1]), self.exp(b[n][1])
            for k, dom, cod in [("Forward", x, y), ("Backward", y, x)]:
                if bad and j == 17 and k == "Forward":
                    cod = self.add("const", {"name": self.decl(("False",)), "us": []})
                self.identity(f"LVIITypeCheck{j:02d}{k}", dom, cod)
        assert not set(public) & self.used
        return {
            "previous_max": self.before,
            "new_max": (self.n, self.l, self.e),
            "checks": len(self.proofs),
            "direct_constant_names": len(self.used),
        }


def verify_suffix(base, suffix, trees, a, b, public, *, bad=False):
    """Reconstruct every emitted arrow, with IDs in the new base.

    Use the external constant table and the read-back expression shapes.
    The code never consults the writer's caches, ID mappings or proof list.
    """
    required = {}
    raw = []
    for line in suffix.read_bytes().splitlines():
        d = json.loads(line)
        raw.append(d)
        if "const" in d:
            required[d["const"]["name"]] = None
        if "proj" in d:
            required[d["proj"]["typeName"]] = None
    references = {
        show(node[1]): node[1] for node in trees.nodes if node[0] in {"const", "proj"}
    }
    references.setdefault("False", ("False",))
    with base.with_suffix(".tsv").open() as f:
        for line in f:
            i, _, n, *_ = line.split("\t")
            if int(i) in required:
                assert required[int(i)] is None
                required[int(i)] = references[n]
    assert all(v is not None and show(v) not in public for v in required.values())
    n, l, e = last_ids(base)
    names, levels, expr = {}, {0: ("zero",)}, {}
    seen = []
    for d in raw:
        if "in" in d:
            n += 1
            assert d["in"] == n and d["str"]["pre"] == 0 and set(d) == {"in", "str"}
            names[n] = d["str"]["str"]
        elif "il" in d:
            l += 1
            assert d.pop("il") == l
            levels[l] = level(d, required.__getitem__, levels)
        elif "ie" in d:
            e += 1
            assert d.pop("ie") == e
            expr[e] = trees.node(one_expr(d, required.__getitem__, levels, expr))
        else:
            assert set(d) == {"thm"}
            rec = d["thm"]
            assert rec["all"] == [n] and rec["name"] == n and not rec["levelParams"]
            seen.append(
                (
                    names[n],
                    trees.nodes[expr[rec["type"]]],
                    trees.nodes[expr[rec["value"]]],
                )
            )
    assert len(seen) == 2 * len(public) == len(names)
    zero = trees.ids[("bvar", 0)]
    for i, (name, typ, term) in enumerate(seen):
        row = i // 2 + 1
        label = public[row - 1]
        left, right = a[label][1], b[label][1]
        if i % 2:
            left, right = right, left
        assert name == f"LVIITypeCheck{row:02d}" + ("Backward" if i % 2 else "Forward")
        if bad and row == 17 and not i % 2:
            right = trees.ids[("const", ("False",), ())]
        assert typ == ("forallE", "default", left, right), name
        assert term == ("lam", "default", left, zero), name
    return {"readback": len(seen), "external_names": len(required)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gln", type=Path)
    parser.add_argument("challenge", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("comparison", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--append-to", type=Path, action="append", default=[])
    parser.add_argument(
        "--corrupt",
        action="store_true",
        help="replace forward target 17 by False, for a negative control",
    )
    args = parser.parse_args()
    if not __debug__:
        parser.error("assertions required")
    sys.setrecursionlimit(10000)
    public, _, _ = configure(args.gln)
    trees = Trees()
    a, b = trees.read(args.challenge), trees.read(args.candidate)
    with args.comparison.open() as f:
        r = compare(trees, a, b, read_match(f), public)
    result = {"declarations": len(a), "deltas": r, "public": public, "generated": {}}
    for path in args.append_to:
        tag = "bad" if args.corrupt else "bridge"
        suffix = path.with_suffix("." + tag)
        with suffix.open("wb") as w:
            writer = Writer(path, path.with_suffix(".tsv"), trees, w)
            info = writer.run(a, b, public, bad=args.corrupt)
        info.update(verify_suffix(path, suffix, trees, a, b, public, bad=args.corrupt))
        info["sha256"] = hashlib.sha256(suffix.read_bytes()).hexdigest()
        result["generated"][suffix.name] = info
        print(suffix.name, info)
    for n in public:
        if n in r:
            print(n, str(r[n])[:395])
    args.out.write_text(
        json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()

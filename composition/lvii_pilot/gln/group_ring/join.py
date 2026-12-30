"""Replay a replacement proof with the *published* separation theorem type.

Inputs are filtered j-export 3.1 files and matching .tsv tables from terms.cpp.
Preserve the entire reference through the final expression. Emit the new proof
and the additional declarations it needs, using the reference for ALL shared
constants. Reuse the exact type expression of the last reference declaration.
Prune to the theorem afterwards and have the independent kernel check that file.
"""

import argparse
import json
from pathlib import Path

from ..conversion import last_ids

CLAIM = "SolubleTowers.algebraicTwistSeparation_holds"


def declarations(file):
    names = {}
    with file.with_suffix(".tsv").open() as f:
        for line in f:
            i, tag, n, _ = line.split("\t", 3)
            assert n not in names
            names[n] = (int(i), tag)
    assert names[n][1] == "thm" and n == CLAIM
    return names


def component(d):
    t = "str" if "str" in d else "num"
    obj = d[t]
    return obj["pre"], t, obj["str" if t == "str" else "i"]


def source_names(candidate):
    parts = {}
    with candidate.open("rb") as f:
        for line in f:
            if line.startswith(b'{"in":'):
                node = json.loads(line)
                assert node["in"] == len(parts) + 1 and component(node) not in parts
                parts[component(node)] = node["in"]
    assert len(parts) == last_ids(candidate)[0]
    return parts


def transport_public(public, parts, w, last):
    lookup = {0: 0}
    used = [0] * (len(parts) + 1)
    final = None
    with public.open("rb") as f:
        for line in f:
            assert final is None
            if line.startswith(b'{"in":'):
                obj = json.loads(line)
                pre, k, x = component(obj)
                i = parts.get((lookup.get(pre), k, x))
                if i is not None:
                    assert not used[i]
                    lookup[obj["in"]] = i
                    used[i] = obj["in"]
            elif line.startswith(b'{"thm":'):
                z = json.loads(line)["thm"]
                if z["name"] == last:
                    assert z["all"] == [last] and z["levelParams"] == []
                    final = z
                    continue
            w.write(line)
    assert final is not None
    return used, final


class Merge:
    def __init__(self, base, candidate, w):
        self.base = base
        self.candidate = candidate
        self.w = w
        self.n, self.l, self.e = last_ids(base)
        self.nmap = None

    def send(self, z):
        self.w.write(
            json.dumps(
                z, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            ).encode()
            + b"\n"
        )

    def level(self, k):
        return k + self.l if k else 0

    def expr(self, z):
        z["ie"] += self.e + 1
        if "const" in z:
            d = z["const"]
            d["name"] = self.nmap[d["name"]]
            d["us"] = list(map(self.level, d["us"]))
        elif "sort" in z:
            z["sort"] = self.level(z["sort"])
        elif "app" in z:
            d = z["app"]
            for k in ("arg", "fn"):
                d[k] += self.e + 1
        elif "proj" in z:
            d = z["proj"]
            d["typeName"] = self.nmap[d["typeName"]]
            d["struct"] += self.e + 1
        elif tag := next((x for x in ("letE", "lam", "forallE") if x in z), None):
            d = z[tag]
            d["name"] = self.nmap[d["name"]]
            for k in ("type", "body", "value"):
                if k in d:
                    d[k] += self.e + 1
        else:
            assert set(z) & {"bvar", "natVal", "strVal"}

    def declaration(self, z):
        z["name"] = self.nmap[z["name"]]
        z["levelParams"] = [self.nmap[k] for k in z["levelParams"]]
        z["type"] += self.e + 1
        if "value" in z:
            z["value"] += self.e + 1
        if "induct" in z:
            z["induct"] = self.nmap[z["induct"]]
        for k in ("ctors", "all"):
            if k in z:
                z[k] = [self.nmap[i] for i in z[k]]
        for rule in z.get("rules", []):
            rule["ctor"] = self.nmap[rule["ctor"]]
            rule["rhs"] += self.e + 1

    def write(self):
        old = declarations(self.base)
        new = declarations(self.candidate)
        overlap = old.keys() & new.keys()
        shared = {new[n][0]: old[n][0] for n in overlap}
        target = old[CLAIM][0]
        self.nmap, orig = transport_public(
            self.base, source_names(self.candidate), self.w, target
        )
        for i, j in shared.items():
            assert self.nmap[i] == j
        assert all(old[n][1] == new[n][1] for n in overlap)
        added = 0
        skipped = 0
        done = False
        with self.candidate.open("rb") as f:
            for line in f:
                assert not done
                z = json.loads(line)
                if "meta" in z:
                    assert z["meta"]["format"]["version"] == "3.1.0"
                    continue
                if "in" in z:
                    i = z["in"]
                    if self.nmap[i]:
                        continue
                    self.n += 1
                    self.nmap[i] = self.n
                    z["in"] = self.n
                    d = z.get("str", z.get("num"))
                    d["pre"] = self.nmap[d["pre"]]
                elif "il" in z:
                    z["il"] += self.l
                    if "param" in z:
                        z["param"] = self.nmap[z["param"]]
                    elif "succ" in z:
                        z["succ"] = self.level(z["succ"])
                    else:
                        k = "max" if "max" in z else "imax"
                        z[k] = list(map(self.level, z[k]))
                elif "ie" in z:
                    self.expr(z)
                else:
                    ((kind, rec),) = z.items()
                    decls = (
                        [v for k in ("types", "ctors", "recs") for v in rec[k]]
                        if kind == "inductive"
                        else [rec]
                    )
                    if decls[0]["name"] in shared and decls[0]["name"] != new[CLAIM][0]:
                        assert all(d["name"] in shared for d in decls)
                        skipped += len(decls)
                        continue
                    assert kind in ("thm", "def", "inductive", "opaque")
                    for d in decls:
                        assert d["name"] not in shared or d["name"] == new[CLAIM][0]
                        self.declaration(d)
                        added += 1
                    if kind == "thm" and rec["name"] == target:
                        assert rec["levelParams"] == [] and rec["all"] == [target]
                        z = {"thm": dict(orig, value=rec["value"])}
                        done = True
                self.send(z)
        assert skipped == len(overlap) - 1 and added + skipped == len(new) and done
        print(
            "kept reference declarations",
            len(old) - 1,
            "reused",
            skipped,
            "added",
            added,
            "final name",
            target,
            "exact type",
            orig["type"],
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "candidate", "output"):
        p.add_argument(k, type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error("assertions required")
    with args.output.open("xb") as writer:
        Merge(args.base, args.candidate, writer).write()

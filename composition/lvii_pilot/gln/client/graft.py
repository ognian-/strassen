"""Change one application in a published proof, then check the resulting export.

Write only the suffix. Concatenate the unmodified byte prefix of the indicated
size and the suffix to obtain the intermediate to pass to terms, reach and
prune. Check the pruned selection in a kernel. No re-elaboration of other
applications, name guesses, new assumptions, replacement of shared definitions
or edits to the source repository.
"""

import argparse
import json
import mmap
from pathlib import Path

from ..conversion import last_ids
from ..group_ring.join import Merge, component, source_names

STEP = "SolubleTowers.step1"
ALT = "SolubleTowers.step1_replacement"
REDUCED = "SolubleTowers.step1_reduced"
SMALL = "SolubleTowers.step1_diagonal"
USE = "SolubleTowers.M.assembled_auxiliary_statement"
ROOT = "SolubleTowers.M.tpu"
ORIGINAL = "SolubleTowers.algebraicTwistSeparation_holds"
GSTEP = "AdmissibleClasses.T.step1G_of"
GALT = "AdmissibleClasses.T.step1G_replacement"
GREDUCED = "AdmissibleClasses.T.step1G_reduced"
QSTEP = "SolubleTowers.N.sep1"
QALT = "SolubleTowers.N.sep1_replacement"
QREDUCED = "SolubleTowers.N.sep1_reduced"
QCORE = "SolubleTowers.Qb.core_single"
REPLACEMENTS = {STEP: ALT, GSTEP: GALT, QSTEP: QALT}
REQUIRED = {STEP: {REDUCED, SMALL}, GSTEP: {GREDUCED}, QSTEP: {QREDUCED, QCORE}}


def target_name(names):
    root = next(reversed(names))
    assert root == ROOT or root in REPLACEMENTS
    if root == ROOT:
        assert STEP in names and ORIGINAL in names and USE in names
        return USE
    return root


def additions_for(target):
    # For theorem extensions there is no replacement. Track exactly the
    # supplied fresh theorem names while transporting the other declarations.
    if isinstance(target, frozenset):
        return target
    client = STEP if target == USE else target
    return REQUIRED[client] | {REPLACEMENTS[client]}


def table(file):
    entries = {}
    with file.with_suffix(".tsv").open() as f:
        for line in f:
            i, tag, n, _ = line.split("\t", 3)
            assert n not in entries
            entries[n] = (int(i), tag)
    return entries


def select(base, full, keep):
    before, after = table(base), table(full)
    target = target_name(before)
    assert not (REPLACEMENTS.keys() | {ORIGINAL}) & after.keys()
    assert additions_for(target) <= after.keys() - before.keys()
    assert all(after[n][1] == before[n][1] for n in before.keys() & after.keys())
    lines = [f"{i}\t{tag}\t{n}\n" for n, (i, tag) in after.items() if n not in before]
    keep.write_text("".join(lines))
    return {"reference": len(before), "candidate": len(after), "additional": len(lines)}


def expr_at(data, target, stop):
    """Binary search in a file with strictly increasing expression IDs."""
    low, high = 0, stop
    key = b'"ie":'
    while low < high:
        mid = (low + high) // 2
        k = data.find(key, mid, high)
        if k < 0:
            k = data.rfind(key, low, high)
        if k < 0:
            break
        a = data.rfind(b"\n", 0, k) + 1
        b = data.find(b"\n", k) + 1
        assert low <= a < b <= high
        rec = json.loads(data[a:b])
        index = rec["ie"]
        if index == target:
            return rec
        if target < index:
            high = a
        else:
            low = b
    raise ValueError(f"unknown expression {target}")


def spine(read, i):
    args = []
    while "app" in (e := read(i)):
        args.append(e["app"]["arg"])
        i = e["app"]["fn"]
    return i, args[::-1]


def replace_call(read, emit, size, names, old_value, new_name):
    """Match tPc ... (step1 I algebraicTwistSeparation_holds ...) ... exactly."""

    def assert_name(i, s):
        assert read(i)["const"] == {"name": names[s][0], "us": []}, s

    def put(z):
        nonlocal size
        size += 1
        emit(dict(z, ie=size))
        return size

    def apply(i, args):
        for arg in args:
            i = put({"app": {"fn": i, "arg": arg}})
        return i

    head, args = spine(read, old_value)
    assert_name(head, "SolubleTowers.tPc")
    assert len(args) == 8
    client, sub = spine(read, args[2])
    assert_name(client, STEP)
    assert len(sub) == 6
    assert_name(sub[0], "SolubleTowers.M.I")
    assert_name(sub[1], ORIGINAL)
    smaller = put({"const": {"name": new_name, "us": []}})
    args[2] = apply(smaller, [sub[0], *sub[2:]])
    return apply(head, args)


def match_names(data, parts):
    """Map all already present names. Profiles of overlapping constants are checked later."""
    lookup = {0: 0}
    used = [0] * (len(parts) + 1)
    key = b'\n{"in":'
    start = 0
    while (i := data.find(key, start)) >= 0:
        start = data.find(b"\n", i + 1)
        z = json.loads(data[i + 1 : start])
        p, k, s = component(z)
        j = parts.get((lookup.get(p), k, s))
        if j is not None:
            assert not used[j]
            lookup[z["in"]] = j
            used[j] = z["in"]
    return used


def locate(data, ident):
    token = (
        b'\n{"thm":{"all":['
        + str(ident).encode()
        + b'],"levelParams":[],"name":'
        + str(ident).encode()
        + b","
    )
    offset = data.rfind(token) + 1
    assert offset > 0
    stop = data.find(b"\n", offset) + 1
    assert offset < stop <= len(data)
    thm = json.loads(data[offset:stop])["thm"]
    assert thm["name"] == ident and thm["all"] == [ident] and thm["levelParams"] == []
    return offset, stop, thm


class Graft(Merge):
    def additions(self, target):
        # The candidate is an open selection of the new declarations only.
        new = table(self.candidate)
        lookup = {i: n for n, (i, _) in new.items()}
        outputs = {}
        last = self.e
        count = 0
        with self.candidate.open("rb") as f:
            for line in f:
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
                    assert z["ie"] == last + 1
                    last += 1
                else:
                    ((kind, rec),) = z.items()
                    assert kind in ("thm", "def", "inductive", "opaque")
                    all_decl = (
                        [d for k in ("types", "ctors", "recs") for d in rec[k]]
                        if kind == "inductive"
                        else [rec]
                    )
                    for d in all_decl:
                        label = lookup[d["name"]]
                        self.declaration(d)
                        count += 1
                        if label in additions_for(target):
                            assert kind == "thm" and d["levelParams"] == []
                            outputs[label] = d
                self.send(z)
        assert count == len(new) and set(outputs) == additions_for(target)
        return outputs, last

    def write_suffix(self):
        before = table(self.base)
        new = table(self.candidate)
        assert set(before).isdisjoint(new)
        target = target_name(before)
        with (
            self.base.open("rb") as f,
            mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data,
        ):
            cut, stop, old = locate(data, before[target][0])
            assert len(data) - stop < 1 << 24
            self.nmap = match_names(data, source_names(self.candidate))
            # The only declarations left after the client are the two consumers.
            later = []
            for line in data[stop:].splitlines():
                z = json.loads(line)
                if set(z) & {"il", "in", "ie"}:
                    self.w.write(line + b"\n")
                else:
                    assert "thm" in z
                    later.append(z)
            assert [z["thm"]["name"] for z in later] == (
                [before[n][0] for n in ("SolubleTowers.M.tpt", ROOT)]
                if target == USE
                else []
            )
            extra, maximum = self.additions(target)
            if target in REPLACEMENTS:
                value = extra[REPLACEMENTS[target]]["value"]
            else:
                value = replace_call(
                    lambda i: expr_at(data, i, cut),
                    self.send,
                    maximum,
                    before,
                    old["value"],
                    extra[REDUCED]["name"],
                )
            self.send({"thm": dict(old, value=value)})
            for z in later:
                self.send(z)
        return {
            "cut": cut,
            "reused_type": old["type"],
            "old_value": old["value"],
            "new_value": value,
            "changed": target,
            "kept_after": len(later),
            "last_ids": last_ids(self.base),
        }


def report(path):
    names = table(path)
    root = next(reversed(names))
    assert root == ROOT or root in REPLACEMENTS
    for name in REPLACEMENTS:
        assert (name in names) == (root == name)
    assert (USE in names) == (root == ROOT)
    client = STEP if root == ROOT else root
    assert REQUIRED[client] <= names.keys()
    assert not (set(REPLACEMENTS.values()) | {ORIGINAL}) & names.keys()
    forbidden = {
        "SolubleTowers.S1.exists_heckePair_ratio_" + s
        for s in ("prod_ramified", "orderOf_gt")
    }
    if root == QSTEP:
        forbidden = {
            "SolubleTowers.Qb.core",
            "SolubleTowers.Qb.exists_char_conj_ratio_prod_ramified",
            "SolubleTowers.Qb.exists_char_conj_ratio_orderOf_gt",
        }
    if root == ROOT:
        forbidden.add("SolubleTowers.AlgebraicTwistSeparation")
    assert not (forbidden & names.keys()), forbidden & names.keys()
    return {
        "closure": len(names),
        "claim": list(names)[-1],
        "without": sorted(forbidden | {REPLACEMENTS[client], ORIGINAL}),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="cmd", required=True)
    for k in ("select", "suffix"):
        a = modes.add_parser(k)
        for arg in ("base", "candidate", "output"):
            a.add_argument(arg, type=Path)
    modes.add_parser("report").add_argument("base", type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error("assertions required")
    if args.cmd == "select":
        result = select(args.base, args.candidate, args.output)
    elif args.cmd == "suffix":
        with args.output.open("xb") as w:
            result = Graft(args.base, args.candidate, w).write_suffix()
    else:
        result = report(args.base)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))

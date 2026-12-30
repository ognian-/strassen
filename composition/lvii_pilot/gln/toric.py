"""Trace selected Chapter 6 operations in the published solution values."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .anchors import ARCHIVE, REVISION
from .routes import backwards, distances, packing, parsed_rows

REQUESTS = (
    "FormsOfAllRanks.Main.riemannHypothesis",
    "FormsOfAllRanks.Main.criticalLine",
    "Grand.riemannHypothesis_of_shtukas",
    "Grand.criticalLine_of_shtukas",
    "Grand.nonempty_shtukas",
    "Grand.Shtukas",
    "Grand.Shtukas.signed",
    "Grand.Numbers.Signed",
    "Grand.Sign.signed",
    "Grand.Sign.sign_free",
    "Grand.HodgeSignConclusion.sign_within",
    "Grand.Setting.exists_variety",
    "Grand.Variety.Cover.exists_variety",
    "Grand.Numbers.SeesChains",
    "Grand.Place.seesChains",
    "Grand.Place.seesChain",
    "Grand.Place.numbers_act",
    "Grand.Setting.num_map",
    "Grand.Setting.num_act",
    "Grand.Setting.num_eq_smul",
    "Grand.Setting.vol_cube",
    "Grand.Setting.signed",
    "Grand.Lower.num_comap",
    "Grand.Lower.vol_smul",
    "Grand.Chow.of_posPart_sq",
    "Grand.Numbers.eq_smul",
    "Grand.Toric.map_prod_eq",
    "Grand.Toric.IsValuation.exists_numbers",
    "Grand.Toric.SegExact.exists_numbers",
    "Grand.Toric.Monomials.exists_numbers",
    "Grand.Volume.Monos.Filled.exists_numbers",
    "Grand.Volume.IsUnits.filled",
    "Grand.Volume.IsUnits.numbers",
    "Grand.Volume.IsUnits.Fills.hull_eq",
    "Grand.Volume.IsUnits.Fills.mul",
    "Grand.Volume.IsUnits.Fills.hull_le",
    "Grand.Limit.exists_setting",
    "AbelianMotives.Shtukas",
)
MISSING = {
    "FormsOfAllRanks.Main.criticalLine",
    "Grand.criticalLine_of_shtukas",
    "Grand.Volume.IsUnits.Fills.hull_le",
}
RANKS = "FormsOfAllRanks.Main.riemannHypothesis"
PERIODS = "FormsAsCovers.Blur.Periods.Acts.exists_invariant"
OTHER = "AbelianMotives.Shtukas"
TRIALS = (
    "Grand.Setting.num_map",
    "Grand.Setting.vol_cube",
    "Grand.Toric.map_prod_eq",
    "Grand.Chow.of_posPart_sq",
    "Grand.Volume.Monos.Filled.exists_numbers",
)


def requests(a):
    assert a["revision"] == REVISION
    return "".join(
        f"R\t{a['roots'][x]['declaration']}\n" for x in a["public"]
    ) + "".join(f"P\t{n}\n" for n in REQUESTS)


def trace(g, d, start, end):
    if start not in d:
        return None
    data = [start]
    while data[-1] != end:
        node = data[-1]
        data.append(next(x for x in g[node] if x in d and d[x] + 1 == d[node]))
    return data


def find(g, names, roots, probes, a):
    by_name = {v: k for k, v in names.items()}
    assert len(by_name) == len(g)
    assert [a["roots"][x]["id"] for x in a["public"]] == roots
    assert [names[i] for i in probes] == [x for x in REQUESTS if x not in MISSING]
    first = [by_name[n] for n in (RANKS, PERIODS)]
    primary = [a["roots"][x]["id"] for x in a["primary"]]
    use = set(roots + probes + first)
    rev = backwards(g)
    distances_by_root = {}
    branches = {}
    witnesses = {}
    common = [*range(1, 19), *range(20, 25)]
    for t in probes:
        name = names[t]
        d = distances(rev, t)
        assert [i + 1 for i, x in enumerate(roots) if x in d] == (
            [26] if name == OTHER else common
        )
        distances_by_root[name] = [d.get(x) for x in roots]
        walks = [trace(g, d, x, t) for x in first]
        branches[name] = walks
        for walk in walks:
            if walk:
                use.update(walk)
        if name in TRIALS:
            item = {}
            for label, sources in (("primary", primary), ("two", first)):
                p = packing(g, sources, t, rev, d)
                assert p["size"] == (3 if label == "primary" else 2)
                use.update(p["early"] + p["late"])
                for walk in p["paths"]:
                    use.update(walk)
                item[label] = p
            witnesses[name] = item
    entries = {}
    for s, k in ((first[0], 4), (first[1], 2)):
        d = distances(rev, s)
        p = trace(g, d, roots[k - 1], s)
        assert p
        entries[names[s]] = p
        use.update(p)
    assert [names[i] for i in branches["Grand.Setting.num_map"][0]] == [
        RANKS,
        "Grand.nonempty_shtukas",
        "Grand.Place.numbers_act",
        "Grand.Setting.num_map",
    ]
    assert [names[i] for i in branches["Grand.Setting.num_map"][1]] == [
        PERIODS,
        "Grand.Setting.num_act",
        "Grand.Setting.num_map",
    ]
    assert branches["Grand.Setting.num_act"][0] is None
    assert (
        branches["Grand.Chow.of_posPart_sq"][0][-2] == by_name["Grand.Place.edge_pos"]
    )
    return {
        "revision": REVISION,
        "requests": list(REQUESTS),
        "absent": sorted(MISSING),
        "vertices": len(g),
        "arcs": sum(len(r) for r in g.values()),
        "roots": roots,
        "distances": distances_by_root,
        "source_to_branch": entries,
        "branches": first,
        "from_branches": branches,
        "packing": witnesses,
        "names": {str(x): names[x] for x in use},
    }


def audit(path, a):
    block = path.read_bytes()
    with TemporaryDirectory() as tmp:
        clean = Path(tmp) / "routes.tsv"
        rows = block.splitlines(keepends=True)
        assert [r.decode().strip()[2:] for r in rows if r.startswith(b"X\t")] == sorted(
            MISSING
        )
        clean.write_bytes(b"".join(r for r in rows if not r.startswith(b"X\t")))
        result = find(*parsed_rows(clean, a), a)
    result["routes_sha256"] = hashlib.sha256(block).hexdigest()
    result["requests_sha256"] = hashlib.sha256(requests(a).encode()).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?")
    parser.add_argument("--write", type=Path)
    args = parser.parse_args()
    a = json.loads((ARCHIVE / "gln_terms.json").read_text())
    if not args.input:
        print(requests(a), end="")
        return
    r = audit(args.input, a)
    data = json.dumps(r, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
    if args.write:
        args.write.write_text(data)
    else:
        assert data == (ARCHIVE / "gln_toric.json").read_text()
    print(r["vertices"], r["arcs"], len(r["packing"]))


if __name__ == "__main__":
    main()

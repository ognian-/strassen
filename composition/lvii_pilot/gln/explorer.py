"""Assemble the offline proof explorer from the checked, small JSON archives."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

from .anchors import ARCHIVE, REVISION, targets

HERE = Path(__file__).parent
PAGE = HERE / "paths.html"
START = '<script id="archive" type="application/json">'
END = "</script>"

TITLES = [
    "Arithmetic dictionary",
    "Cusp forms as covers",
    "Ramanujan–Selberg",
    "Standard and pair RH",
    "Base change and induction",
    "Purity and RH",
    "Eigenvalue one quarter",
    "Cuspidal correspondence",
    "Functoriality",
    "Galois to automorphic",
    "Automorphic RH and Sato–Tate",
    "Automorphic to Galois",
    "De Rham arithmetic data",
    "Weight–monodromy",
    "Artin type",
    "Abelian varieties",
    "Smooth proper motives",
    "Section conjecture",
    "p-curvature",
    "Ramanujan bundle",
    "RH for motives",
    "Automorphy for motives",
    "Grand RH",
    "Eigenvalue bundle",
    "Points and zeros",
    "Shtukas",
    "Period rings",
    "Arthur form",
    "Generic temperedness",
]


def grades(public):
    out = {}
    for line in (HERE / "coverage.md").read_text().splitlines():
        if m := re.match(
            r"^\| (\d+) \| .*?\| (Same operation|Control|Open|Reuse) \|", line
        ):
            number = int(m[1])
            key = public[number - 1]
            assert key not in out and "`" + key + "`" in line, (key, line)
            out[key] = [number, TITLES[number - 1], m[2]]
    assert list(out) == public
    assert Counter(row[2] for row in out.values()) == {
        "Same operation": 8,
        "Control": 13,
        "Open": 3,
        "Reuse": 5,
    }
    return out


def read(key):
    return json.loads((ARCHIVE / f"gln_{key}.json").read_bytes())


def package():
    a, p, u, f = map(read, ["terms", "paths", "routes", "anchors"])
    assert a["revision"] == f["revision"] == REVISION
    assert set(f["locations"]) | set(f["missing_or_ambiguous"]) == targets()
    assert not (set(f["locations"]) & set(f["missing_or_ambiguous"]))
    meta = grades(a["public"])
    assert [k for k in a["public"] if meta[k][2] != "Reuse"] == a["primary"]
    assert set(p["roots"]) == set(a["roots"])
    counts = Counter()
    for x, root in a["roots"].items():
        assert root["id"] == int(p["roots"][x])
        for y, probe in a["clients"].items():
            routes = p["routes"].get(x, {}).get(y, {})
            for mode in ("first_type", "value", "first_value"):
                path = routes.get(mode)
                identity = x == y and mode == "value"
                assert (path is not None or identity) == (x in probe[mode]), (
                    x,
                    y,
                    mode,
                )
                if path is None:
                    continue
                counts[mode] += 1
                if path == "value":
                    path = routes["value"]
                tokens = path.split()
                assert int(tokens[-1][1:]) == probe["id"]
                assert tokens[0][0] == ("t" if mode == "first_type" else "v")
                for t in tokens:
                    assert t[1:] in p["terms"] and t[0] in ("t", "v")
                    if mode == "value":
                        assert t.startswith("v")
    assert counts == a["path_counts"]
    for k, c in u["packing"].items():
        assert len(c["paths"]) == c["size"] == len(c["early"]) == len(c["late"])
        seen = set()
        for path in c["paths"]:
            assert path[-1] == a["clients"][k]["id"]
            assert all(str(t) in u["names"] for t in path)
            assert not seen.intersection(path[:-1])
            seen.update(path[:-1])
            assert set(c["early"]).intersection(path) and set(c["late"]).intersection(
                path
            )
    return {"a": a, "p": p, "u": u, "source": f["locations"], "labels": meta}


def render(page, data):
    head, tail = page.split(START)
    _, foot = tail.split(END, 1)
    text = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    safe = text.replace("&", r"\u0026").replace("<", r"\u003c").replace(">", r"\u003e")
    return head + START + safe + END + foot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write", action="store_true", help="replace only the data in paths.html"
    )
    args = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions")
    page = PAGE.read_text()
    data = package()
    new = render(page, data)
    if args.write:
        PAGE.write_text(new)
    elif new != page:
        parser.error("stale explorer data")
    print(len(data["source"]), "anchors,", len(new.encode()), "bytes")


if __name__ == "__main__":
    main()

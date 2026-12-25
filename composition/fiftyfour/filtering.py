"""Capped exact reconstruction alongside pinned sibling controls."""

from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from ..fortyseven.common import get
from . import _larch as u
from . import _project
from . import _trees as tr

LIMITS = (6, 18, 216)
GUARD = 4096


def verify(r, case, dag):
    from u30_suffix import expand
    from u32_center import orient
    from u32_support import signature, support

    names = expand(dag, str(len(dag)), 2 * r.all + 1)
    crew = [orient(t, r.all + 1) for t in names]
    assert all(r.price(t) == case["stats"]["price"] for t in crew)
    assert sorted(tr.rank(t) for t in crew) == case["support"]["ranks"]
    assert (
        signature(*support(dag, str(len(dag)), r.all + 1))
        == case["support"]["signature"]
    )
    return len(dag) + sum(v[3].count("/") for v in dag) + r.size


def limits(r, method, bill):
    checks = []
    for k in LIMITS:
        if bill <= k * r.quota:
            checks.append([True, bill])
        else:
            d, _, _, lines, _ = _project.attempt(r, method, k)
            assert not lines and d["status"] == "refused" and d["total"] <= k * r.quota
            checks.append([False, d["total"]])
    return checks


def python(r, case, policy, prefix, times):
    data, ledger, when, lines, stats = _project.attempt(r, policy, GUARD)
    assert (
        data["status"] == "complete" and ledger[-1]["score"] == case["stats"]["price"]
    )
    assert data["signature"] == case["support"]["signature"]
    assert (ledger[-2]["work"], ledger[-2]["score"], ledger[-2]["champion"]) == prefix
    assert data["visits"] == verify(r, case, lines)
    times[policy] = [row[-2:] for row in when[-3:]]
    d = {
        k: v
        for k, v in data.items()
        if k not in ("signature", "region", "arm", "status", "roots")
    }
    return {"bill": d, "extra": dict(stats), "limits": limits(r, policy, d["total"])}


def native(root, r, case, prefix, times):
    from u35_filter import trial
    from u35_walk import solve

    out = {}
    base, cap, _ = prefix
    reference = None
    for method, job in (("eight", solve), ("filter", trial)):
        start = perf_counter()
        info, bill, lines, extra = job(root, r, 8, cap, GUARD * r.quota - base)
        t = times[method] = {"elapsed": perf_counter() - start}
        for k in list(info):
            if k.endswith(("_wall", "_cpu")) or k == "rss":
                t[k] = info.pop(k)
        assert t["rss"] < 2**20
        assert (info["price"], info["count"]) == (
            case["stats"]["price"],
            case["stats"]["names"],
        )
        if reference is None:
            reference = lines
        else:
            assert lines == reference
        total = bill + base
        fits = []
        for k in LIMITS:
            if total > k * r.quota:
                z, paid, dag, _ = job(root, r, 8, cap, k * r.quota - base)
                assert not dag and not z["count"] and z["price"] == -1
                fits.append([False, base + paid])
            else:
                fits.append([True, total])
        out[method] = {
            "bill": dict(total=total, visits=verify(r, case, lines), **info),
            "extra": extra,
            "limits": fits,
        }
    x, y = out.values()
    e = y["extra"]
    assert (
        x["bill"]["total"] + e["queries"] + e["rows"]
        == y["bill"]["total"] + e["excluded"]
    )
    return out


def evaluate(root, case, clockbook):
    from u34_walk import attempt

    r = u.local(case)
    times = clockbook[r.name] = {}
    paid, fee, champion, _, _ = attempt(r, "PR-cover", None)
    assert fee < 6 * r.quota
    prefix = (fee, paid[champion], tr.name(champion))
    out = {
        p: python(r, case, p, prefix, times)
        for p in ("BLOCKS", "PROJECT", "ADAPT", "CENTER", "DIRECT")
    }
    method = "DIRECT" if 2 * (prefix[1] - r.lower) <= r.width else "BLOCKS"
    for policy in ("PROJECT", "ADAPT"):
        diff = out[policy]["extra"]
        d = out[policy]["bill"]
        orig = out["BLOCKS"]["bill"]
        debit = sum(
            diff.get(k, 0) for k in ["size", "read", "write", "project", "lookup"]
        )
        assert orig["exact"] - d["exact"] == diff.get("saved_tests", 0)
        assert orig["total"] - d["total"] == orig["exact"] - d["exact"] - debit
        assert orig["visits"] == d["visits"]
    if r.size >= 10:
        out.update(native(root, r, case, prefix, times))
    times["high_water_kib"] = getrusage(RUSAGE_SELF).ru_maxrss
    assert times["high_water_kib"] < 2**20
    return {
        "key": r.name,
        "initial": r.score,
        "quotas": [r.quota * k for k in LIMITS],
        "prefix": prefix,
        "select": method,
        "methods": out,
    }


def run(times, inputs):
    data = get("centroid", inputs)
    check = u.heldout(data)
    path = u.roots()[1] / "larch3-A35-B35.uaa3dHT0/unified/catalogue.bill"
    patterns, joins, writes, *_ = map(int, path.read_text().split())
    with u.imports() as root:
        assert u.build(root, times) == writes
        return {
            "check": check,
            "source": u.PIN,
            "catalogue": [u.CAT, patterns, joins, writes],
            "cases": [evaluate(root, case, times) for case in data],
        }

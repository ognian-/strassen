"""Public offset-only replies and zero-column identity loss on the frozen six edits."""

from base64 import b85decode, b85encode
from collections import Counter, defaultdict
from itertools import pairwise
from json import dumps, loads
from pathlib import Path
from tempfile import NamedTemporaryFile
from unittest.mock import patch
from zlib import compress, decompress

from ..fiftyfour.boxmenu import (
    EDITS,
    WIDTH,
    antichain,
    load,
    reload,
    search,
)
from ..fiftyfour.common import past
from ._offsetkernel import jones, kernel


def partition(rows, addresses, keep=False):
    groups = defaultdict(list)
    for k, row in rows.items():
        key = tuple(row[j] for j in addresses) if addresses is not None else row
        groups[key].append(k)
    return [g for g in groups.values() if keep or len(g) > 1]


def masks(rows, entries):
    """Build only witnessed obligations. Failure to resolve a new pair adds a cut."""
    return [
        sum(1 << j for j in range(WIDTH) if rows[x][j] != rows[y][j])
        for x, y in pairwise(entries)
    ]


def weighted(M, ties):
    """Minimum installed count then minimum number of tied integer rows."""
    from pysat.examples.rc2 import RC2
    from pysat.formula import WCNF

    from ..fiftyfour.boxmenu import bits

    test = WCNF()
    used = 0
    pack = []
    for q in M:
        test.append([i + 1 for i in bits(q)])
        if not q & used:
            used |= q
            pack.append(q)
    base = sum(ties) + 1
    for i, w in enumerate(ties):
        test.append([-(i + 1)], weight=base + w)
    with RC2(test, solver="cadical195") as solver:
        addresses = sorted(i - 1 for i in solver.compute() if 0 < i <= WIDTH)
        k = len(addresses)
        e = sum(ties[i] for i in addresses)
        assert k * base + e == solver.cost
    mask = sum(1 << j for j in addresses)
    assert all(v & mask for v in M) and k >= len(pack)
    return {
        "minimum": k,
        "packing": len(pack),
        "obligations": len(M),
        "addresses": addresses,
        "exceptions": e,
        "storage": (2092 * 208 + 13) * k + 193 * e,
        "masks": list(M),
    }


def separate(rows, ties, old=()):
    flags = list(old)
    rounds = []
    while True:
        certificate = weighted(antichain(flags), ties)
        g = partition(rows, certificate["addresses"])
        rounds.append([certificate["minimum"], len(g), sum(map(len, g))])
        if not g:
            return certificate, rounds
        flags.extend(q for t in g for q in masks(rows, t))


def adapt(rows, old):
    # For each possible initial question, can one more answer always suffice?
    attempts = []
    requests = {}
    shortest = WIDTH
    for j in range(WIDTH):
        groups = sorted(partition(rows, [j]), key=len, reverse=True)
        demands = []
        visits = len(rows)
        for group in groups:
            possible = sum(
                1 << k
                for k in range(WIDTH)
                if len({rows[i][k] for i in group}) == len(group)
            )
            visits += len(group)
            if not possible:
                break
            demands.append(possible)
        else:
            requests[j] = list(antichain(demands))
            shortest = min(shortest, 1 + bool(groups))
        attempts.append(
            [j, len(groups), len(demands), visits if j in requests else None]
        )
    if not requests:
        return {"possible": False, "tests": attempts}
    possible = {i: m for i, m in requests.items() if not m or shortest == 2}
    mask = sum(1 << j for j in old)
    fits = [j for j, m in possible.items() if j in old and all(k & mask for k in m)]
    return {
        "possible": True,
        "tests": attempts,
        "shortest": shortest,
        "old": fits,
        "witness": min((len(m), j) for j, m in possible.items()),
    }


def compare(groups):
    boxes, sigs, table, ties = load(groups)
    live = past(55, "lastcolumn")
    J = live["both"]["addresses"]
    rows = {
        k: tuple(t[0] for t in w) + (None,) * (WIDTH - len(w)) for k, w in table.items()
    }
    for k, row in rows.items():
        for j in J:
            v = reload(table, (k, ()), j)
            assert v == (None if row[j] is None else (row[j], ()))
    # When offset rows differ, any offset distinction also distinguishes
    # every projected surviving reply, regardless of ties. Thus only within-
    # class obligations from the previous panels may remain.
    from ..fiftythree.erasures import groups_of, projected

    fixed = []
    for group in partition(rows, None):
        if len(group) <= 1:
            continue
        small = {k: sigs[k] for k in group}
        for n in range(6, 10):
            for h in groups_of(boxes, small, n).values():
                fixed.extend(projected(boxes, h)[1].values())

    data = {
        "rows": [
            [a, b, [x for x in row if x is not None]] for (a, b), row in rows.items()
        ],
        "ties": ties,
        "fixed": sorted(set(fixed)),
    }
    blob = b85encode(compress(dumps(data, separators=(",", ":")).encode(), 1)).decode()
    payload = [blob[j : j + 128] for j in range(0, len(blob), 128)]
    # Retain exact offset-only data even on failure of the optimization stage.
    with NamedTemporaryFile(
        mode="w", delete=False, prefix="offsets-", suffix=".json"
    ) as f:
        f.write(dumps(payload))
    try:
        answer = price(payload)
    except Exception as e:
        e.add_note("Saved signed projection in " + f.name)
        raise
    Path(f.name).unlink()
    return answer


def price(payload):
    data = loads(decompress(b85decode("".join(payload))))
    rows = {
        (a, b): tuple(row) + (None,) * (WIDTH - len(row)) for a, b, row in data["rows"]
    }
    assert len(rows) == 2092 and all(len(w) == WIDTH for w in rows.values())
    ties, fixed = data["ties"], data["fixed"]
    assert sum(ties) == 228 and max(ties) == 8
    live = past(55, "lastcolumn")
    J = live["both"]["addresses"]
    # Keep one representative per complete-response class.
    allset = partition(rows, None, True)
    H = Counter(map(len, allset))
    reduced = {g[0]: rows[g[0]] for g in allset}
    t = partition(rows, J)
    unresolved = sum(len(g) * (len(g) - 1) // 2 for g in t)
    exceptions = live["rows"][-1]["exceptional"][0]
    prior = {tuple(x) for x, _ in exceptions}
    A = {x: rows[x] for x in sorted(prior)}
    lost = partition(A, None)
    result = {
        "classes": sorted(H.items()),
        "examples": [g for g in allset if len(g) > 1][:10],
        "bank_pairs": unresolved,
        "old_exceptions": [len(prior), lost, partition(A, J)],
        "extra": (max(H) - 1).bit_length(),
    }
    alone, rounds = separate(reduced, [0] * WIDTH)
    joint, cuts = separate(reduced, ties, fixed)
    solo = (2092 * 28 + 9) * alone["minimum"]
    result.update(
        solo=[alone["minimum"], alone["addresses"], solo, rounds],
        joint=[joint, cuts],
        solo_masks=alone["masks"],
        separate=live["fixed"]["storage"] + solo,
    )
    if max(H) == 1:
        result["adaptive"] = adapt(rows, J)
    control = partition(reduced, J)
    result["old_bank_loses"] = len(control)
    result["lost_pairs"] = sum(q * k * (k - 1) // 2 for k, q in H.items())
    result["prior_masks"] = len(set(fixed))
    result["payload"] = payload
    return result


def run(times, inputs):
    # Original signed rows only, ending at translation as in the previous census.
    with patch.object(jones, "kernel", kernel):
        return search(times, 232, 1400000000, EDITS, True, compare)

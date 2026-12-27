"""Advance messages for the complete public book and each width restriction."""

import json
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path

from ._angular import check, digit, refuse, rep
from ._hintcode import assign, cap, cases, common, conflict, project, show, triple_proof
from ._tuplereads import sets


def data():
    return json.loads(Path(__file__).with_name("_hintcert.json").read_text())


@cache
def verify_one(ordered, binary, pattern, key):
    parts = digit(pattern)
    q, U, records = cases(ordered)[key]
    q = cap(q, binary)
    names = readers = peak = 0
    digest = sha256()
    for H in parts:
        t, reply, n = assign(records, H, q)
        names += len(reply)
        readers += n
        peak = max(peak, t)
        digest.update(repr(reply).encode())
    assert readers == sum(a.bit_count() * w for a, w in U)
    return names, readers, peak, digest.hexdigest()


def verify(ordered, binary, t, m, pattern, extras):
    parts = digit(pattern)
    check(parts)
    need = len(parts)
    subset = {
        key: (cap(q, binary), U)
        for key, (q, U, x) in cases(ordered).items()
        if (t is None or t == key[0]) and (m is None or key[1] <= m)
    }
    assert subset
    digest = sha256()
    names = readers = peak = 0
    for key in subset:
        a, b, j, d = verify_one(ordered, binary, pattern, key)
        digest.update(repr((key, d)).encode())
        names += a
        readers += b
        peak = max(peak, j)
    R = [(key, q, U) for key, (q, U) in subset.items()]
    T = triple_proof(R)
    proof = {}
    for key, h, dual in extras:
        q, U = subset[tuple(key)]
        W = common(project(U, h))
        proof[h] = [key, q, *conflict(W, q, dual)]
    banned = sorted(set(T) | set(proof))
    assert all(not any(h & x == x for h in parts) for x in banned)
    lower = refuse(banned, need - 1) if banned else None
    assert (lower is None) == (need == 1)
    return {
        "case": t,
        "through": m,
        "binary": binary,
        "parts": rep(parts),
        "budget": need,
        "contexts": len(subset),
        "assignments": names,
        "lookups": readers,
        "last_trial": peak,
        "sha256": digest.hexdigest(),
        "lower": lower,
        "triples": show(T) if T else None,
        "other": [[rep([h])[0], proof[h]] for h in sorted(proof)],
    }


def run(times, inputs):
    result = {name: [] for name in ("ordered", "jump")}
    setup = set()
    for o, b, t, n, H, L in data():
        assert (o, b, t, n) not in setup
        setup.add((o, b, t, n))
        result["ordered" if o else "jump"].append(verify(o, b, t, n, H, L))
    protocols = sets()
    ids = [i for i, (V, _) in enumerate(protocols) if V]
    assert setup == {
        (o, b, t, n)
        for o in (True, False)
        for b in (True, False)
        for t in (None, *ids)
        for n in ([None] if t != 0 else [None, *range(1, 3 - o)])
    }
    for o in (False, True):
        obs = Counter()
        for key, (q, U, v) in cases(o).items():
            obs[key[0]] += sum(a.bit_count() * w for a, w in U)
        assert all(
            obs[j] == (sum(len(w) >= 2 for w in X) if o else 32 * len(X))
            for j, (X, _) in enumerate(protocols)
        )
    result["legality"] = [[len(X), Q] for X, Q in protocols]
    return result

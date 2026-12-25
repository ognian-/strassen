"""Exact multiset returns. Replay old negative controls and new physical schedules."""

import json
from collections import Counter
from itertools import combinations
from tempfile import TemporaryDirectory
from time import perf_counter

from ..fiftythree import stock as prior
from . import _signed as sign
from .common import old


def model(lang, cases):
    standard = cases[0][1]
    a, b = standard[6:8]

    def side(q):
        return [lang.code(x) for x in q]

    return {
        "live": sorted(side(lang.live)),
        "protected": sorted(side(lang.protected)),
        "standard": [[len(s), *side(s), *side(t)] for s, t in standard],
        "signs": {str(i): [T.index(a), T.index(b)] for i, T, *_ in cases},
    }


def certify(selector, bank, lang, case, payload, S, entry):
    from plan29_input import hydrate_bridge_node

    i, T, k, *_ = case
    params = sign.from_inputs(entry, i)
    X = S[i]
    H = sign.history(*params, X)
    r = sign.ledger(X)
    assert r and all(min(x) > 0 for x in sign.balances(r)[2:])
    N = prior.target(lang.live, T)
    assert sorted(map(lang.code, N)) == H["terminal"]
    A = entry["signs"][str(i)]
    pairs = payload["pairs"]

    def route(W):
        w, out, peak, perm, stop = lang.replay(T, k, lang.decodeorder(W))
        assert not sign.ledger(W) and peak == 31 and perm and stop == 16 and N == out
        assert len(w) == 16 + len(W)
        proof = bank.hydrate(list(w))
        assert max(proof["heights"]) == peak and selector(
            [hydrate_bridge_node(v) for v in proof["steps"]]
        )
        return [len(W) // 2, len(w), peak]

    def insertions(L):
        W, V = sign.insert(X, L, pairs)
        t = sign.history(*params, W, V)
        B, K = sign.insert(X, L, pairs, True)
        rev = sign.history(*params, B, K)
        assert t["slots"] == rev["slots"] == H["slots"]
        assert t["terminal"] == rev["terminal"] == H["terminal"]
        assert sign.ledger(B) == {q: 2 * u for q, u in r.items()}
        assert rev["debt"] == t["debt"]
        return {
            "check": route(W),
            "debt": t["debt"],
            "blocks": [
                [slot, k, m // 2, letters]
                for (slot, _), (_, k, m, letters) in zip(L, t["records"], strict=True)
            ],
        }

    R = {
        "signs": A,
        "initial": len(X) // 2,
        "ledger": sign.balances(r),
        "full": insertions(payload["circuits"][str(i)]),
    }
    if L := payload["planar"].get(str(i)):
        R["two"] = insertions(L)
        assert all(len(q[-1]) <= 2 for q in R["two"]["blocks"])
    if codes := payload["subsequences"].get(str(i)):
        shorter = [sign.decode(pairs, *t) for t in codes]
        full = sign.insert(X, payload["circuits"][str(i)], pairs)[0]
        it = iter(sign.normalize(t) for t in full)
        assert len(shorter) < len(full) and all(
            sign.normalize(t) in it for t in shorter
        )
        R["shorter"] = route(shorter)
    return R


def run(times, inputs):
    result = {}
    words = []
    S = sign.source()
    payload = json.loads(sign.FILE.read_text())
    cached = old("stock")

    def visit(T, k, bank, near):
        words.append((tuple(T), k))

    def audit(bank, near, selector):
        lang = prior.Language(bank.live, bank.sealed | {bank.G, bank.Z}, near)
        assert lang.factors == sign.F
        cases = [
            (idx, T, k, *x)
            for idx, (T, k) in enumerate(words)
            for x in lang.openings(T, k)
        ]
        assert len(words) == 594 and Counter(q[2] for q in cases) == {1: 45, 5: 90}
        initial = [q for q in cases if q[2] == 1]
        entry = model(lang, initial)
        result["inputs"] = entry
        assert {tuple(w) for w in entry["signs"].values()} == set(
            combinations(range(6, 16), 2)
        )
        t = perf_counter()
        with TemporaryDirectory() as tmp:
            # Previously established negative and sharpness controls. The 24-join
            # positive witness is retested with all other nominal routes below.
            blocked = prior.blocked(
                prior.build(tmp, "checkpoints"), initial, lang, bank, selector
            )
            four = prior.examine(tmp, cases, lang, bank, selector)
            policy = prior.calendar(
                lang, [(T, k, j, p, v) for _, T, k, j, p, v, h in cases if k == 5]
            )
            assert json.loads(json.dumps([blocked, four, policy])) == [
                cached[x] for x in ("blocked", "pairs", "dates")
            ]
            result["controls"] = {
                "depth": four["orders"],
                "reversals": blocked["back"][-3:],
                "forced": policy["forced"],
            }
        times["old"] = perf_counter() - t
        t = perf_counter()
        solutions = {}
        for q in initial:
            i = q[0]
            if entry["signs"][str(i)][1] > 12:
                continue
            solutions[str(i)] = certify(selector, bank, lang, q, payload, S, entry)
        times["new"] = perf_counter() - t
        assert len(solutions) == 21 and solutions.keys() == payload["circuits"].keys()
        assert solutions["538"]["initial"] == 24
        assert len(set(map(tuple, payload["pairs"]))) == len(payload["pairs"])
        result["cases"] = solutions
        result["auxiliary"] = 2 * sum(q["full"]["check"][0] for q in solutions.values())
        result["counts"] = [
            [31, 117, 72 + len(solutions), 72 + len(solutions)],
            [32, 135, 90 + len(solutions), 90 + len(solutions)],
        ]

    prior.stock.run(times, inputs, visit, normalize=True, audit=audit)
    return result

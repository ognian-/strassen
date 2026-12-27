"""Reprice the two fixed Pascal layouts with stored and replayable slope states."""

from hashlib import sha256
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from ..fortyseven.common import get
from ._pascalstates import (
    METRICS,
    body,
    calls,
    check,
    choices,
    layouts,
    native,
    variants,
)
from ._passages import rank
from .blockfees import envelope
from .pascaldata import unpack

ORDERS = [
    "active",
    "reverse",
    "sweep",
    "shuffle",
    "sample",
    "local",
    "offset",
    "strides",
]


def control(label, rows, bits, ledger, size, blob):
    if label == "one.restart.compact" or ".restart." not in label:
        return
    if label.endswith((".infer", ".last")):
        return
    for name, _, original, digest, opening, traces in rows:
        if name != label.split(".")[0] + "0-" + (
            "pinned" if label.endswith(".pin") else "compact"
        ):
            continue
        assert (
            original == size
            and digest == sha256(blob[:7] + b"\0" + blob[8:]).hexdigest()
        )
        assert opening == ledger[0, [4, 5, 6, 1, 7]].tolist()
        for row, old in zip(ledger[1:8], traces, strict=True):
            query, words, comparisons, misses, spans, cost, split, cross = row[:8]
            assert [
                query,
                ledger[0, 3],
                misses,
                spans,
                cost,
                split,
                words,
                cross,
                comparisons,
            ] == old
        return
    raise AssertionError((label, bits))


def experiment(fn, j, source, prior, prices):
    n, m, X = source
    assert prices[:3] == [n, m, len(X)]
    scheduled = calls(n, m, j, X)
    target = np.array(X, dtype=np.int16)[:, :2]
    models = {}
    results = {}
    for kind, layout in zip(("one", "pair"), prices[-2:], strict=True):
        a, b, _, H = layout
        C, bits, t = rank(a, b, len(X), H)
        mask = sum(1 << l for l, r in enumerate(H[:-1]) if r[0] == b and b != a)
        for model, states, plan in layouts(X, layout):
            key = kind + "." + model
            base = body(X, states, plan)
            models[key] = {
                "lengths": [a, b],
                "rank": [C, bits, t, mask],
                "blocks": [[q, *z] for q, z in zip(states, plan[3], strict=True)],
            }
            verified = False
            for style, policy, flags in choices(kind == "pair", model):
                label = key + "." + style
                data = variants(base, plan, states, model, **flags)
                decoded, measure, read_mask = check(fn, data, policy, scheduled)
                assert read_mask == mask and np.array_equal(decoded, target)
                if not verified:
                    assert body(decoded, states, plan) == base
                    verified = True
                control(label, prior[-1], bits, measure, len(data), data)
                results[label] = [len(data), sha256(data).hexdigest(), measure.tolist()]
    return {
        "job": [n, m, len(X)],
        "trace": sha256(scheduled[1][-4096:].astype("<u2").tobytes()).hexdigest(),
        "models": models,
        "records": results,
    }


def tariffs(totals, idx):
    # Charge all opening work and all service calls. Keep equal slopes.
    records = []
    for name, (b, ledger) in totals.items():
        fields = [u + v for u, v in zip(ledger[0], ledger[idx + 1], strict=True)]
        records.append([name, b, fields[1], fields[2], fields[3], fields[8]])

    def subset(keys):
        return envelope([(k, b, w) for k, b, w, *_ in records if k in keys])

    def states(compare):
        return envelope(
            [
                (k, b + w, totals[k][1][idx + 1][12])
                for k, b, w, *_ in records
                if k in compare
            ]
        )

    return {
        "restart": states(["pair.restart.pin", "pair.carry.pin"]),
        "chosen": states(["pair.restart.pin", "pair.select.pin"]),
        "read_again": subset(["pair.restart.compact", "pair.carry.remember"]),
        "lookup": subset(["pair.carry.remember", "pair.carry.open"]),
        "replay_or_pin": subset(["pair.carry.remember", "pair.carry.pin"]),
        "ordinal": subset(["pair.select.lastopen", "pair.select.open"]),
        "boundary": subset(["pair.select.infer", "pair.select.compact"]),
        "endpoint": subset(
            ["pair.carry.remember", "pair.own.remember", "pair.restart.compact"]
        ),
        "words": envelope([(k, b, w) for k, b, w, q, c, r in records]),
        "misses": envelope([(k, b, c) for k, b, w, q, c, r in records]),
        "comparisons": envelope([(k, b + w, q) for k, b, w, q, c, r in records]),
        "replay": envelope(
            [(k, b, r) for k, b, w, q, c, r in records if k.startswith("pair.carry.")]
        ),
    }


def run(times, inputs):
    S = get("twosizes", inputs)
    X = unpack(get("pascaldata", inputs))
    R = get("passages", inputs)
    rows = []
    with TemporaryDirectory() as folder:
        start = perf_counter()
        fn = native(folder)
        times["compile"] = perf_counter() - start
        for j, (source, prior, layout) in enumerate(
            zip(X, R["streams"], S, strict=True)
        ):
            start = perf_counter()
            rows.append(experiment(fn, j, source, prior, layout))
            times[f"job{j}"] = perf_counter() - start
    totals = {}
    for name in rows[0]["records"]:
        selected = [row["records"][name] for row in rows]
        totals[name] = [
            sum(x[0] for x in selected),
            np.sum([x[2] for x in selected], axis=0).tolist(),
        ]
    return {
        "columns": METRICS,
        "orders": ["opening", *ORDERS],
        "files": rows,
        "totals": totals,
        "tariffs": {name: tariffs(totals, idx) for idx, name in enumerate(ORDERS)},
    }

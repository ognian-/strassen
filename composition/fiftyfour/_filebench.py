"""Measure each standard-codec family in a fresh interpreter, outside decisions."""

import json
import sys
import tracemalloc
from hashlib import sha256
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from ._filecontrols import (
    CODECS,
    STRIDES,
    WORD,
    frame,
    header,
    native,
    read_at,
    sweep,
    unpack,
)
from ._files import cohort, offsets


def trial(codec, stride, data, asks):
    t0 = perf_counter()
    blob = native(codec, data) if stride is None else frame(codec, data, stride)
    t1 = perf_counter()
    decoded = unpack(codec, blob) if stride is None else sweep(blob)
    if decoded != data:
        raise AssertionError("sweep")
    t2 = perf_counter()
    replay = peak = 0
    for pos in asks:
        if stride is not None:
            value, n = read_at(blob, pos)
        elif codec:
            expanded = unpack(codec, blob)
            value, n = expanded[pos], len(expanded)
        else:
            value, n = blob[pos], 1
        if data[pos] != value:
            raise AssertionError("cold read")
        replay += n
        peak = max(n, peak)
    t3 = perf_counter()
    overhead = 0 if stride is None else header(blob)[-1]
    return (
        blob,
        (overhead, replay, peak),
        {"encode": t1 - t0, "sweep": t2 - t1, "lookup": t3 - t2},
    )


def footprint(f, *args):
    tracemalloc.start()
    result = f(*args)
    high = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return result, high


def measure(codec):
    samples = {
        f"{t}.{name}": (data, offsets(t, int(name.split(".")[0])))
        for t in (2, 3)
        for name, data in cohort(t).items()
    }
    rss = lambda: getrusage(RUSAGE_SELF).ru_maxrss
    clock = {"before_kib": rss()}
    largest = max((a for a, _ in samples.values()), key=len)
    rows = {}
    for s in (None, *STRIDES):
        table = {}
        digest = sha256()
        timing = {}
        for i, (name, (data, asks)) in enumerate(samples.items()):
            blob, details, times = trial(codec, s, data, asks)
            for op, elapsed in times.items():
                timing[op] = timing.get(op, 0) + elapsed
                if i == 0:
                    timing["first_" + op] = elapsed
            digest.update(WORD.pack(len(blob)))
            digest.update(blob)
            table[name] = [len(blob), *details]
        title = (
            (CODECS[codec] + f"/{s}")
            if s is not None
            else "Native" + CODECS[codec] + "/0"
        )
        rows[title] = [digest.hexdigest(), table]
        # Trace independently, so allocation sampling cannot affect elapsed times.
        if s is None:
            blob, enc = footprint(native, codec, largest)
            decoded, dec = footprint(unpack, codec, blob)
        else:
            blob, enc = footprint(frame, codec, largest, s)
            decoded, dec = footprint(sweep, blob)
        if decoded != largest:
            raise AssertionError("memory sample")
        clock[title] = {**timing, "encode_traced": enc, "decode_traced": dec}
    clock["after_kib"] = rss()
    return rows, clock


if __name__ == "__main__":
    print(json.dumps(measure(int(sys.argv[1]))))

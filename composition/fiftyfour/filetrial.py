"""Fingerprint all sources and price the four native and restartable baselines."""

import json
import sys
from collections import Counter
from hashlib import sha256
from itertools import pairwise
from math import fsum, log2
from subprocess import check_output

from ._filecontrols import CODECS, STRIDES, WORD, versions
from ._files import REVISION, ROOT, cohort, offsets, path, source


def entropy(data, k):
    """Empirical conditional price in millibits. Prefix literal, counts unpriced."""
    prefix = Counter()
    joint = Counter()
    for i in range(k, len(data)):
        prefix[data[i - k : i]] += 1
        joint[data[i - k : i + 1]] += 1

    def information(law):
        return fsum(n * log2(n) for n in law.values())

    return round(
        1000 * (8 * min(k, len(data)) + information(prefix) - information(joint))
    )


def triples(data):
    return Counter(zip(data, data[1:], data[2:]))


def manifest():
    rows = {}
    known = {}
    for t in range(4):
        for name, data in cohort(t).items():
            group, v = name.split(".")
            g = int(group)
            key = f"{t}.{name}"
            digest = sha256(data).hexdigest()
            if known.setdefault(digest, t) != t:
                raise AssertionError("source shared between splits")
            row = [len(data), digest, *[entropy(data, k) for k in range(3)]]
            if v == "original":
                row.append(
                    sha256(
                        b"".join(WORD.pack(pos) for pos in offsets(t, g))
                    ).hexdigest()
                )
            elif v == "euler":
                old = source(t, g)
                if (
                    old[0] != data[0]
                    or old[-1] != data[-1]
                    or Counter(pairwise(old)) != Counter(pairwise(data))
                ):
                    raise AssertionError("lost transitions")
                row.append((triples(old) - triples(data)).total())
            rows[key] = row
    return rows


def run(times, inputs):
    revision = versions()
    files = {}
    hashes = {}
    replay = {}
    for codec in CODECS:
        rows, clock = json.loads(
            check_output(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "composition.fiftyfour._filebench",
                    str(codec),
                ],
                cwd=ROOT,
            )
        )
        times[CODECS[codec]] = clock
        for method, (digest, table) in rows.items():
            hashes[method] = digest
            stride = int(method.split("/")[-1])
            for key, (size, header, reads, peak) in table.items():
                t, g, v = key.split(".")
                n = len(source(int(t), int(g), v))
                if method.startswith("Native"):
                    expected = 0
                else:
                    expected = 6 + (
                        4 * ((n - 1) // stride) if codec and stride and n else 0
                    )
                if expected != header:
                    raise AssertionError("frame charge")
                readsizes = [
                    min(stride, n - pos // stride * stride) if stride else n
                    for pos in offsets(int(t), int(g))
                ]
                if not codec:
                    readsizes = [1] * len(readsizes)
                if [sum(readsizes), max(readsizes)] != [reads, peak]:
                    raise AssertionError("access contract")
                files.setdefault(key, {})[method] = [size, size]
                channel = str(stride) if codec else "raw"
                verified = replay.setdefault(key, {}).setdefault(channel, [reads, peak])
                if verified != [reads, peak]:
                    raise AssertionError("inconsistent read work")
    return {
        "libraries": revision,
        "revision": REVISION,
        "paths": {str(t): [path(t, g) for g in range(13, 18)] for t in range(4)},
        "source_columns": "bytes sha256 empirical_millibits_order_0_1_2 [original: offsets_sha256 | euler: changed_triples]",
        "sources": manifest(),
        "stream_sha256": hashes,
        "file_columns": "cold_bytes amortized_bytes",
        "files": files,
        "access_columns": "128 reads: total source bytes decoded and peak per call. Sweep exactly source length. All raw modes agree.",
        "access": replay,
        "framing": "Native 0. Framed raw 6. Other framed 6 plus 4 per chunk after the first. No private model bytes.",
        "access_classes": list(STRIDES),
    }

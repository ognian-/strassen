"""Materialize and independently read all LIV dictionary file winners."""

from hashlib import sha256
from resource import RUSAGE_SELF, getrusage
from sys import getsizeof
from time import perf_counter

from ._bookcodec import (
    NAMES,
    STRIDES,
    Reader,
    aligned,
    fit,
    index,
    training,
    values,
)
from ._booksearch import (
    FIELDS,
    accelerator,
    installed,
    optimize,
    random_reads,
    rows,
    select,
    write,
)
from ._files import cohort, offsets, source


def space(obj):
    seen = set()

    def count(x):
        if id(x) in seen:
            return 0
        seen.add(id(x))
        n = getsizeof(x)
        if isinstance(x, dict):
            n += sum(count(k) + count(v) for k, v in x.items())
        if isinstance(x, (tuple, list, set)):
            n += sum(map(count, x))
        return n

    return count(obj)


def install(times):
    public = {}
    for i, name in enumerate(NAMES, 1):
        start = perf_counter()
        v = values(i) if i != 15 else ()
        d = index(i)
        tab = installed(i)
        if v:
            rows(i, ())
        times["setup_" + name] = perf_counter() - start
        times["decoder_bytes_" + name] = space((v, d))
        public[name] = [len(d[0]), sum(map(len, d[0])), max(d[1]), tab.nbytes]
    return public


def emit(lib, src, q, s, w, positions, digest, clocks):
    start = perf_counter()
    blob, bill = write(src, q, s, w)
    mid = perf_counter()
    if Reader(blob).decode() != src:
        raise AssertionError("independent sweep")
    finish = perf_counter()
    replay, samples = random_reads(lib, blob, Reader(blob), positions)
    if samples != bytes(src[i] for i in positions):
        raise AssertionError("independent reads")
    clocks[0] += mid - start
    clocks[1] += finish - mid
    clocks[2] += perf_counter() - finish
    digest.update(len(blob).to_bytes(4))
    digest.update(blob)
    return blob, bill, replay


def one(lib, src, profiles, positions, times):
    audit = {}
    sizes = {}
    winners = {step: [[], []] for step in STRIDES}
    digest = sha256()
    replay = {}
    for i, name in enumerate(NAMES, 1):
        start = perf_counter()
        searches = [optimize(lib, src, i, e, profiles[i]) for e in range(3)]
        mid = perf_counter()
        witness = sum(q.memory() for q in searches)
        measurements = [0.0] * 3
        for s, step in enumerate(STRIDES):
            method = f"{name}/{step}"
            cold, cm, options = select(searches, s)
            warm, wm, _ = select(searches, s, True)
            for ls, total in zip(winners[step], (cold, warm)):
                ls.append(total)
            sizes[method] = [cold[0], warm[0]]
            q = searches[cold[2] // 4 % 3]
            blob, bill, expanded = emit(
                lib, src, q, s, cold[2] % 4, positions, digest, measurements
            )
            if warm[2] != cold[2]:
                q = searches[warm[2] // 4 % 3]
                blob, _, _ = emit(
                    lib, src, q, s, warm[2] % 4, positions, digest, measurements
                )
            # Amortized transfer elides exactly the installed descriptor.
            setup = aligned(q.setup())
            small = blob[:6] + blob[6 + len(setup) :]
            assert len(small) == warm[0] and small[:6] + setup + small[6:] == blob
            check = [
                len(src),
                expanded,
                max(
                    min(
                        len(src) - (x // (step or len(src))) * (step or len(src)),
                        step or len(src),
                    )
                    for x in positions
                ),
            ]
            assert replay.setdefault(str(step), check) == check
            audit[method] = [
                cold[2],
                cm,
                warm[2],
                wm,
                *bill,
                *(t[0] for t in options),
                *(t[1] for t in options),
            ]
        times[name] = [mid - start, *measurements, perf_counter() - start]
        del searches, q
    for step, twins in winners.items():
        name = f"Book/{step}"
        sizes[name] = [min(L)[0] for L in twins]
        audit[name] = [
            v
            for L in twins
            for v in (min(L)[3], sum(1 << (t[3] - 1) for t in L if t[0] == min(L)[0]))
        ]
    return sizes, {
        "digest": digest.hexdigest(),
        "rows": audit,
        "replay": replay,
        "witness": witness,
    }


def run(times, inputs):
    result = {
        "public": install(times),
        "files": {},
        "audit": {},
        "models": {},
        "fields": [
            "cold_mode",
            "cold_mask",
            "shared_mode",
            "shared_mask",
            *FIELDS,
            "12 cold bytes",
            "12 cold unpadded bits",
        ],
        "envelope": ["cold_row", "cold_mask", "shared_row", "shared_mask"],
        "replay": ["sweep", "random128", "max_materialized"],
    }
    start = perf_counter()
    profiles = {}
    for g in range(1, 18):
        freq = tuple(training(source(0, g)).items())
        profiles[g] = {i: fit(freq, i) for i in range(1, 16)}
        result["models"][str(g)] = {
            NAMES[i - 1]: [list(m.learned), list(m.named), list(m.depths)]
            for i, m in profiles[g].items()
            if i in (1, 13, 14, 15)
        }
    times["fit"] = perf_counter() - start
    with accelerator() as lib:
        for t in range(4):
            for key, src in cohort(t).items():
                g = int(key.split(".")[0])
                k = f"{t}.{key}"
                times[k] = {}
                sizes, audit = one(lib, src, profiles[g], offsets(t, g), times[k])
                if t >= 2:
                    result["files"][k] = sizes
                result["audit"][k] = audit
    times["peak_RSS_KiB"] = getrusage(RUSAGE_SELF).ru_maxrss
    return result

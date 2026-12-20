"""Independent replay of every outside branch of the new hyperplanes."""

from .common import HERE, batch, get


def replay(name, times, inputs):
    jobs = []
    for k, group in get(name, inputs).items():
        for m, bad, i, u, c, *rest in group:
            assert bool(bad) == bool(c)
            good = rest[4:]
            jobs.append((k, [m, i, u, c, len(good), *good]))
    return batch(
        "span_check",
        jobs,
        times,
        10 if name == "revisit" else 5,
        HERE.parent / "twentythree",
    )


def run(times, inputs):
    assert not any(r[1] for v in get("outer", inputs).values() for r in v)
    return {
        p: replay(p, times.setdefault(p, {}), inputs) for p in ["matrix", "revisit"]
    }

"""Preserve XX through XXVIII population prefixes and advance to 1024."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from ..campaign22 import ARCHIVE
from ..campaign23 import ARCHIVE as XXIII
from ..campaign24 import ARCHIVE as XXIV
from ..campaign25 import ARCHIVE as PRIOR
from ..campaign26 import ARCHIVE as PRIOR26
from ..campaign27 import ARCHIVE as PRIOR27
from ..twentytwo.nine import ARCHIVE as XX
from ..twentytwo.nine import compile_sources, survey, variants


def extend(times, tail=None, end=1024):
    old = json.loads((XX / "population.json").read_text())
    prior = json.loads((ARCHIVE / "nine.json").read_text())
    previous = json.loads((XXIII / "nine.json").read_text())
    latest = json.loads((XXIV / "nine.json").read_text())
    prior25 = json.loads((PRIOR / "nine.json").read_text())
    prior26 = json.loads((PRIOR26 / "nine.json").read_text())
    prior27 = json.loads((PRIOR27 / "nine.json").read_text())
    from ..twentynine.common import old as panel

    prior28 = panel("nine")
    tags = {}
    jobs = []
    with TemporaryDirectory() as d:
        path = Path(d)
        compile_sources(path)
        cpp = path / "more.cpp"
        src = cpp.read_text()
        assert src.count("b.live.size() : 192;") == 1
        cpp.write_text(src.replace("b.live.size() : 192;", f"b.live.size() : {end};"))
        fresh = survey("more", [(k, []) for k, _ in variants()], times, 3, path)
        for k, lines in fresh.items():
            tags[k] = {}
            prev = {m: tag for m, tag, earlier, *_ in prior[k] if not earlier}
            last = {r[0]: r[1] for r in previous[k]}
            seen = set()
            for line in lines:
                tag, n, r, *ms = line.split()
                if not tag.endswith("9"):
                    continue
                a = list(map(int, ms))
                b = old[k][tag]
                assert (int(n), int(r)) == (b["count"], b["rejected"])
                assert a[:128] == b["sample"] and len(set(a)) == len(a) == min(
                    end, int(n) - int(r)
                )
                for m in a[128:192]:
                    assert prev[m] == tag
                    seen.add(m)
                assert a[192:256] == [m for m in last if last[m] == tag]
                assert a[256:320] == [r[0] for r in latest.get(k, []) if r[1] == tag]
                assert a[320:384] == [r[0] for r in prior25.get(k, []) if r[1] == tag]
                assert a[384:448] == [r[0] for r in prior26.get(k, []) if r[1] == tag]
                assert a[448:512] == [r[0] for r in prior27.get(k, []) if r[1] == tag]
                assert a[512:576] == [r[0] for r in prior28.get(k, []) if r[1] == tag]
                if tail is not None:
                    assert a[576:640] == [r[0] for r in tail.get(k, []) if r[1] == tag]
                from ..thirtytwo.common import old as previous30

                assert a[640:704] == [
                    r[0] for r in previous30("nine").get(k, []) if r[1] == tag
                ]
                from ..thirtytwo.common import prev as p31

                assert a[704:768] == [
                    r[0] for r in p31("nine").get(k, []) if r[1] == tag
                ]
                from ..thirtythree.common import get

                assert a[768:832] == [
                    r[0] for r in get("nine").get(k, []) if r[1] == tag
                ]
                from .common import get as prior33

                assert a[832:896] == [
                    r[0] for r in prior33("nine").get(k, []) if r[1] == tag
                ]
                start = 896
                if end > 1024:
                    from ..thirtyfive.common import get as control

                    assert a[896:1024] == [
                        r[0] for r in control("nine").get(k, []) if r[1] == tag
                    ]
                    start = 1024
                if end > 1152:
                    from ..thirtysix.common import get as control35

                    assert a[1024:1152] == [
                        r[0] for r in control35("nine").get(k, []) if r[1] == tag
                    ]
                    start = 1152
                if end > 1280:
                    from ..thirtyseven.common import get as control36

                    assert a[1152:1280] == [
                        r[0] for r in control36("nine").get(k, []) if r[1] == tag
                    ]
                    start = 1280
                if end > 1408:
                    from ..thirtyeight.common import get as control37

                    assert a[1280:1408] == [
                        r[0] for r in control37("nine").get(k, []) if r[1] == tag
                    ]
                    start = 1408
                if end > 1536:
                    from ..thirtynine.common import get as control38

                    assert a[1408:1536] == [
                        r[0] for r in control38("nine").get(k, []) if r[1] == tag
                    ]
                    start = 1536
                if end > 1664:
                    from ..forty.common import get as control39

                    assert a[1536:1664] == [
                        r[0] for r in control39("nine").get(k, []) if r[1] == tag
                    ]
                    start = 1664
                if end > 1792:
                    from ..fortyone.common import get as control40

                    assert a[1664:1792] == [
                        r[0] for r in control40("nine").get(k, []) if r[1] == tag
                    ]
                    start = 1792
                if end > 1920:
                    from ..fortytwo.common import get as control41

                    assert a[1792:1920] == [
                        r[0] for r in control41("nine").get(k, []) if r[1] == tag
                    ]
                    start = 1920
                if end > 2112:
                    from ..fortythree.common import get as control42

                    assert a[1920:2112] == [
                        r[0] for r in control42("nine").get(k, []) if r[1] == tag
                    ]
                    start = 2112
                for m in a[start:]:
                    assert m not in prev
                    tags[k][m] = tag
            assert seen == prev.keys()
            masks = list(tags[k])
            jobs.extend((k, masks[j : j + 12]) for j in range(0, len(masks), 12))
        answers = survey("nine", jobs, times, 3, path)
    result = {}
    for k, lines in answers.items():
        result[k] = []
        for m, line in zip(tags[k], lines, strict=True):
            z = list(map(int, line.split()))
            assert z[0] == m and len(z) == 22
            result[k].append(
                [m, tags[k][m], z[1], z[2] - z[17], *z[10:14], z[7] - z[21]]
            )
    return result


def run(times, inputs):
    from ..thirty.common import old

    return extend(times, old("nine"))

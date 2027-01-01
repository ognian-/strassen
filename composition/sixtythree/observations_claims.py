"""Recompute every eligible owner on the restored triangle table."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from subprocess import run as invoke
from tempfile import TemporaryDirectory

from ..fiftynine.nine import TARIFF, children, nonzero
from ..fiftyseven.choicesbase import past
from ..sixtyone import observations_triangles as tri
from ._write import emit


def batches():
    old = past(59, "nine")["other"]
    for j, _, m, _, _ in past(62, "observations_joint")["assignments"]["receipts"]:
        if m > 1:
            yield 48, j, *old[j]
    for j, row in enumerate(past(63, "observations_restore")["fresh"]):
        yield 49, j, *row


def inputs(data):
    out = [str(len(data))]
    stash = {}
    for k, j, l, W, c, v in data:
        for p in W:
            P = tuple(p)
            if P not in stash:
                cells = [list(nonzero(s)) for s in children(P)]
                assert len(cells) == 64
                stash[P] = "\n".join(" ".join(map(str, [len(S), *S])) for S in cells)
            out.append(stash[P])
        out += [" ".join(map(str, [1, 0, *TARIFF[48]])), "-1 " * 9]
    return "\n".join(out) + "\n"


def run():
    data = list(batches())
    source = Path(tri.__file__).with_suffix(".cpp").read_text()
    # Charge one actual child at a parent with zero private requests.
    # Such a child can be any of the 64 choices. Return the bit set
    # of all feasible slack locations rather than the first one.
    patches = [
        ("a[i]=quote(i,X[i]).first;", "a[i]=std::max(1,quote(i,X[i]).first);"),
        ("Fees ex{};", "int kept=0; Fees ex{}; Fees initial=a;"),
        (
            "count[z]++;",
            "if(z==2){kept|=512;for(int u=0;u<9;++u) if(a[u]>initial[u])kept |= 1<<u;} count[z]++;",
        ),
        ('<<limits<<"\\n";', '<<limits<<" "<<kept<<"\\n";'),
    ]
    for x, y in patches:
        assert source.count(x) == 1
        source = source.replace(x, y)
    with TemporaryDirectory() as d:
        path = Path(d) / "owners"
        invoke(
            ["c++", "-x", "c++", "-std=c++20", "-O2", "-", "-o", path],
            text=True,
            input=source,
            check=True,
        )
        raw = check_output([path], text=True, input=inputs(data)).splitlines()
    output = []
    counters = Counter()
    for (k, j, l, W, c, v), row in zip(data, raw, strict=True):
        s, a, b, h, *_, limits, kept = map(int, row.split())
        assert s == 49 - k and a + b + h == (9 if s else 1)
        if h and s:
            assert h == (kept & 511).bit_count()
        counters[k, int(bool(v)) if k == 49 else 0, bool(h)] += 1
        output.append([k, j, a, b, h, limits, kept & 511])
    return {
        "records": output,
        "summary": [[*k, v] for k, v in sorted(counters.items())],
    }


if __name__ == "__main__":
    emit(run)

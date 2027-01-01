"""Price disclosure from selected early receipts, with both later extremes."""

import subprocess
import tempfile
from pathlib import Path

from ..sixtyone import movement_display as m
from ._write import emit

BODY = r"""
int sold;
bool heard(int i,int h) {
    return (sold>>(i>2 ? 5 : 2*i+h-1))&1;
}
"""
TEST = r"""
void assay() {
    for(int rule:{2,6}) {
        auto a=top(rule,0,true);
        int val[64]={};
        for(int mask=0;mask<64;++mask) {
            for(int j=0;j<mask;++j)if((j&mask)==j&&val[j])val[mask]=1;
            if(val[mask])continue;
            sold=mask;
            when=99;
            joint.clear();
            auto b=top(rule,a.fit,false);
            if(b.actual==a.actual)val[mask]=1;
            printf("%d %d %lld\n",rule,mask,b.actual-a.actual);
            fflush(stdout);
        }
    }
}
"""


def wire():
    path = Path(m.__file__).with_suffix(".cpp")
    old = path.read_text()
    old = old[: old.index("bool heard(")] + BODY + old[old.index("Cost clip(") :]
    old = (
        old[: old.index("void assay()")]
        + TEST
        + old[old.index("} // namespace advice") :]
    )
    return old, path.parent


def mask(fees, step):
    return sum(
        int((2 * a + step) // (2 * step) != (2 * b + step) // (2 * step)) << i
        for i, (a, b) in enumerate(fees)
    )


def run():
    old = m.read("movement_display", 61)
    root = old[2]["roots"]
    for i in [0, 1]:
        assert all(
            old[i]["roots"][r]["deadline"] < 2 and old[i]["roots"][r]["price"][1][1] > 0
            for r in ("prepaid", "commit")
        )
    src, folder = wire()
    wire_input = list(m.models())[-1][1]
    with tempfile.TemporaryDirectory() as d:
        exe = Path(d) / "movement"
        subprocess.run(
            ["g++", "-std=c++20", "-O2", "-I", folder, "-x", "c++", "-", "-o", exe],
            input=src,
            text=True,
            check=True,
        )
        report = subprocess.check_output(
            [exe], text=True, input=wire_input
        ).splitlines()
    tests = [list(map(int, r.split())) for r in report]
    values = list(map(int, wire_input.split()))
    fees = [
        (values[j + t] * m.MS, values[j + 2 + t])
        for j in range(11, len(values), 28)
        for t in range(2)
    ][1:]
    out = []
    for rule, name in [(2, "prepaid"), (6, "commit")]:
        good = [v for r, v, k in tests if r == rule and k == 0]
        assert good and [w for r, v, w in tests if r == rule and v == 0] == [
            root[name]["loss"][-1]
        ]
        counts = []
        for step in range(1, 602):
            a = mask(fees, m.MS * step)
            early = a & 31
            assert step > 1 or a == 2**17 - 1
            floor = early + 32 * int(a >> 5 == 2**12 - 1)
            ceiling = early + 32 * int(a >> 5 != 0)
            code = [int(any(v & u == v for v in good)) for u in (floor, ceiling)]
            if not counts or code != counts[-1][1]:
                counts.append([step, code])
        out.append([name, good, counts])
    return {
        "tests": tests,
        "prices": out,
        "fees": fees,
        "earlier": [v["roots"]["commit"]["price"][1] for v in old],
    }


if __name__ == "__main__":
    emit(run)

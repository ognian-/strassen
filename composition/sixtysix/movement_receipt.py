"""One disclosure on receipt two, conditional on having paid receipt one."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ..sixtytwo import movement_receipts as prev
from ._write import emit

test = r"""
void assay() {
    for(int rule:{2,6}) {
        auto a=top(rule,0,true);
        for(int mode=0;mode<5;mode++) {
            sold=mode;
            when=99;
            joint.clear();
            auto b=top(rule,a.fit,false);
            printf("%d %d %lld\n",rule,mode,b.actual-a.actual);
            fflush(stdout);
        }
    }
}
"""


def run():
    old, folder = prev.wire()
    src = (
        old[: old.index("void assay()")]
        + test
        + old[old.index("} // namespace advice") :]
    )
    src = src.replace(
        "bool split) {\n  if (c <", "bool split, int seen=0) {\n  if (c <"
    )
    src = src.replace("601 + c, b};", "601 + c + (split?0:seen)*2000000, b};")
    src = src.replace("pending && heard(i, 0)", "pending && sold==4")
    src = src.replace(
        "ask && heard(i, 1)",
        """ask &&
       ((i==0 && sold!=3)||(i>0 && seen && sold>=1 && sold!=4)||
        (i>2 && sold==4))""",
    )
    # sold 1 is restricted to immediate 1,2. sold 2 permits every later receipt.
    src = src.replace(
        "i>0 && seen && sold>=1 && sold!=4",
        "i>0 && seen && (sold==2||(sold==3&&i<=2)||(sold==1&&i==2))",
    )
    src = src.replace(
        "room - loss.fit, informed);",
        "room - loss.fit, informed, seen || (ask && (sold!=1 || i==1)));",
    )
    assert "seen ||" in src and "seen=0" in src
    with TemporaryDirectory() as d:
        exe = Path(d) / "receipt"
        subprocess.run(
            ["g++", "-std=c++20", "-O2", "-I", folder, "-x", "c++", "-", "-o", exe],
            input=src,
            text=True,
            check=True,
        )
        s = subprocess.check_output(
            [exe], text=True, input=list(prev.m.models())[-1][1]
        )
    print(s, flush=True)
    return [list(map(int, r.split())) for r in s.splitlines()]


if __name__ == "__main__":
    emit(run)

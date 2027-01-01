"""A fourth replacement per path at the two exposed addresses."""

from itertools import islice
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stopaddress import games
from ..fiftysix._datescope import instance, replay
from ..fortyseven.common import past
from ..sixty.choicesbase import emit


def report(rows):
    results = []
    for (shape, A, V, T), (s, cert), record in zip(
        islice(games(), 2), past(58, "choicesprefix"), rows, strict=True
    ):
        assert s == shape
        proofs = []
        for g, _, tree, book, _ in cert:
            if tree:
                bill, addresses, queries, minsize, hist = replay(V, A, tree, book[0], 2)
                assert bill <= g
                proofs.append([g, len(tree), bill, addresses, queries, minsize, hist])
        assert min(r[0] for r in proofs) == 17
        results.append([s, 9 + int(s[0] == 3), len(T), record, proofs])
    return {"limit": 80000000, "panels": results}


def run():
    output = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "edits"
        source = Path(__file__).parent.parent / "sixty" / "choicesedits.cpp"
        check_output(
            ["g++", "-std=c++20", "-O3", "-march=native", str(source), "-o", str(exe)]
        )
        for sh, A, V, T in islice(games(), 2):
            rows, n = instance(V, A)
            stream = [
                (len(rows), n, len(T), 9 + (sh[0] == 3)),
                *rows,
                *T,
                (4, 80000000),
            ]
            s = check_output(
                [str(exe)],
                input="".join(" ".join(map(str, row)) + "\n" for row in stream),
                text=True,
            )
            output.append(list(map(int, s.split())))
    return report(output)


if __name__ == "__main__":
    emit(run)

"""Explicit service books for fourteen and six actions, including a damaged stop signal."""

from pathlib import Path
from string import ascii_lowercase, ascii_uppercase

from ..fiftyfive.stopaddress import games
from ..fiftyfour.common import past
from ._datescope import books, replay


def unpack(s):
    nodes = []
    code = iter(s)

    def visit():
        i = len(nodes)
        nodes.append([])
        v = next(code)
        if v in ascii_lowercase:
            nodes[i] = [-1, ascii_lowercase.index(v), 0]
        else:
            nodes[i] = [(ascii_uppercase + "01").index(v), visit(), visit()]
        return i

    assert visit() == 0 and not list(code)
    return nodes


def installs(index, A, V):
    rows = []
    for line in Path(__file__).with_name("_largequeries.txt").read_text().splitlines():
        name, bill, p, q, data = line.split()
        if len(p) != len(A):
            continue
        X, Y = list(map(int, p)), list(map(int, q))
        T = unpack(data)
        for b in (-1, {"n14a": 2, "n14c": 4, "n14d": 5, "n6e": 2}[name]):
            book = books(X, Y, b)
            check = replay(V, A, T, book, b)
            assert check[0] == int(bill)
            rows.append([name, len(T), b, book, check])
        if name == "n6e":
            book = books([4, 4, 5, 5, 5, 5], [3] * 6, 4)
            check = replay(V, A, T, book, 4)
            assert check[0] == 16
            rows.append([name, len(T), 4, book, check])
    return rows


def envelope(rows):
    costs = []
    for a in range(7):
        costs.append(min(c for b, c in rows if b <= a))
    return costs


def run(times, inputs):
    S = past(55, "stopaddress")
    out = []
    for i, (shape, A, V, T) in enumerate(list(games())[:2]):
        rows = installs(i, A, V)
        originals = []
        for b, c, _m, P, U, _ in S[i]["combined"]:
            x = [k for k, w in P]
            y = [k for k, w in U]
            for h in range(8):
                try:
                    book = books(x, y, h)
                except (AssertionError, StopIteration):
                    continue
                check = replay(V, A, T, book, h)
                assert check[0] == c
                originals.append([b, c, h, book, check])
                break
        assert len(originals) == 4
        reliable = [(b, c) for b, c, *_ in originals]
        exposed = [(h, c) for b, c, h, *_ in originals]
        for _, _, b, book, w in rows:
            reliable.append(((len(book[0]) - 1).bit_length(), w[0]))
            if b >= 0:
                exposed.append((b, w[0]))
        out.append(
            {
                "shape": shape,
                "new": rows,
                "old": originals,
                "reliable": envelope(reliable),
                "exposed": envelope(exposed),
            }
        )
    assert out[0]["reliable"][:4] == [19, 16, 15, 14]
    assert out[0]["exposed"][:6] == [19, 19, 16, 16, 15, 14]
    assert out[1]["reliable"][:4] == [18, 17, 16, 15]
    assert out[1]["exposed"][:6] == [18, 18, 17, 17, 16, 15]
    return out

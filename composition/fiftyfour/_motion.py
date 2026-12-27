"""LIV moving models and their public decoder tables."""

from dataclasses import dataclass
from functools import cache
from itertools import pairwise, product

from ..liv_pilot.frames import VALUES
from ._compass import board

MODELS = (
    "square",
    "line",
    "matched",
    "delta",
    "fixed",
    "fixedline",
    "paid",
    "paidline",
    "hex",
    "triangle",
)
WIDTHS = (1, 2, 4, 0)
ACCESS = (0, 64, 256)
AXES = ((1, 0), (0, 1), (-1, 0), (0, -1), (-1, 1), (1, -1))


def reflect(i):
    return 9 - abs((i - 1) % 16 - 8)


def move(model, state, j, o):
    i = state[0]
    if i == j and not model.startswith("paid"):
        return state
    if model == "delta":
        return j, j - i
    if model in ("fixedline", "paidline"):
        return j, reflect(j + (1, 2, -1, -2)[o])
    if model in ("line", "matched"):
        jump = 2 if model == "matched" and 3 <= j <= 6 and abs(j - i) > 1 else 1
        return j, reflect(j + (jump if j > i else -jump))
    shape = model if model in ("hex", "triangle") else "square"
    cells = board(shape).coords[:9]
    x, y = cells[j - 1]
    if model in ("paid", "fixed"):
        a, b = AXES[o]
    else:
        u, v = board(shape).move(i, j)
        if shape == "hex":
            u, v = 2 * u + v, 2 * v + u
        axes = (
            (AXES[0], AXES[2], AXES[1], AXES[3])
            if shape == "square"
            else AXES[: 6 if shape == "hex" else 4]
        )
        a, b = max(axes, key=lambda t: t[0] * u + t[1] * v)
    for sign in (1, -1):
        cand = x + sign * a, y + sign * b
        if cand in cells:
            return j, cells.index(cand) + 1
    return j, j


@dataclass(frozen=True)
class Table:
    model: str
    states: tuple
    pred: bytes
    step: bytes
    orientations: int

    @property
    def size(self):
        return len(self.states)

    def advance(self, s, j, o=0):
        if not j:
            return s
        return self.step[(s * 9 + j - 1) * self.orientations + o]

    def footprint(self):
        return len(self.pred) + len(self.step) + len(VALUES)

    def transport(self):
        """Transport through row-major memory addresses and back to wire order."""
        assert self.model == "square"
        cells = board("square").coords[:9]
        pi = bytes(sorted(range(9), key=lambda j: cells[j][::-1]))
        inv = bytes(pi.index(j) for j in range(9))
        # Each transported row stores the forecast as an address, then
        # successors by address. State IDs retain the wire order.
        rows = [
            bytes([inv[self.pred[s] - 1], *(self.advance(s, j + 1) for j in pi)])
            for s in range(self.size)
        ]
        return Table(
            "square",
            self.states,
            bytes(pi[row[0]] + 1 for row in rows),
            bytes(row[inv[j] + 1] for row in rows for j in range(9)),
            1,
        )


@cache
def table(model):
    if model not in MODELS:
        raise ValueError(model)
    orientations = 4 if model.startswith("paid") else 1
    states = [(1, {"triangle": 3, "delta": 1}.get(model, 2))]
    step = bytearray()
    for state in states:
        for j, o in product(range(1, 10), range(orientations)):
            to = move(model, state, j, o)
            if to not in states:
                states.append(to)
            step.append(states.index(to))
    pred = bytes(reflect(i + q) if model == "delta" else q for i, q in states)
    padding = 8 if model == "line" else 0
    return Table(
        model,
        tuple(states),
        pred + bytes(padding),
        bytes(step) + bytes(9 * padding),
        orientations,
    )


def boundaries(n, access, forced=None):
    if forced is not None:
        if access or not (1 <= forced <= n or n == forced == 0):
            raise ValueError("invalid forced restart")
        return (0, forced, n) if forced < n else (0, n)
    return (0, n) if not access or not n else (*range(0, n, access), n)


def forced_start(data):
    return next((i for i in range(1, len(data)) if data[i] not in VALUES), len(data))


def group(n, access, policy):
    return (
        6
        + (4 if policy == 3 else 0)
        + (((n - 1) // access) * (4 + int(policy == 0)) if access and n else 0)
    )


def actions(t, s, data, pos, end, w, policy):
    """Reference generator, ordered by width, name, orientation."""
    for size in (1, 2, 4) if not w else (w,):
        if pos + size > end:
            continue
        x = int.from_bytes(data[pos : pos + size])
        prefix = 0 if w else 1 + (size > 1)
        yield prefix + 1 + 8 * size, size, 0, 0, s
        for j, v in enumerate(VALUES, 1):
            d = x - v
            gamma = 2 * (2 * abs(d) - (d < 0) + 1).bit_length() - 1
            base = prefix + 2 + 3 * (t.pred[s] != j) + gamma + 2 * (t.orientations == 4)
            for o in range(t.orientations):
                yield base, size, j, o, 0 if policy == 2 else t.advance(s, j, o)


@cache
def fixed(x):
    def price(j):
        if not j:
            return 9
        d = x - VALUES[j - 1]
        return 4 + 2 * (2 * abs(d) - (d < 0) + 1).bit_length()

    return 4 * min(range(10), key=price)


def fixed_choices(data):
    return data.translate(bytes(fixed(i) for i in range(256)))


def histories(data, t, w, access, policy, allowed):
    """Lazy enumeration of all witnesses at any specified padded byte budget.

    Traverse backward potentials in decision order. Recompute the table on
    demand, so the complete set needs no exponential file of backpointers.
    """
    cuts = boundaries(len(data), access, forced_start(data) if policy == 3 else None)
    capacity = (allowed - group(len(data), access, policy)) * 8
    costs = {}
    chunks = []
    for a, b in reversed(list(pairwise(cuts))):
        end = b - (b - a) % w if w else b
        chunks.append((a, end, b))
        for s in range(t.size):
            later = costs.get((b, b, s if not policy else 0), 0)
            costs[a, end, s] = 8 * (b - end) + ((later + 7) // 8) * 8
        for pos in range(end - (w or 1), a - 1, -(w or 1)):
            for s in range(t.size):
                costs[a, pos, s] = min(
                    price + costs[a, pos + r, y]
                    for price, r, j, o, y in actions(t, s, data, pos, end, w, policy)
                )
    chunks.reverse()
    todo = [(0, 0, 0, 0, 0, ())]
    while todo:
        k, pos, s, spent, fragment, path = todo.pop()
        if k == len(chunks):
            if spent <= capacity:
                actions_rev = []
                while path:
                    action, path = path
                    actions_rev.append(action)
                yield (
                    spent // 8 + group(len(data), access, policy),
                    tuple(reversed(actions_rev)),
                )
            continue
        a, end, b = chunks[k]
        if spent + fragment + costs[a, pos, s] > capacity:
            continue
        if pos == end:
            price = spent + ((fragment + 7) // 8 + b - end) * 8
            todo.append((k + 1, b, 0 if policy else s, price, 0, path))
            continue
        for price, r, j, o, y in reversed(
            list(actions(t, s, data, pos, end, w, policy))
        ):
            todo.append((k, pos + r, y, spent, fragment + price, ((r, j, o), path)))

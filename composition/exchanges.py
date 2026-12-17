"""Adjacent exchanges of four actual compiler actions and of four sieve tests."""

from collections import Counter, deque
from itertools import combinations, permutations

from .geometry import basis
from .optimize import _install, checked_scheme
from .ownership import owners, quad_masks
from .recovery import sources
from .route_words import _paths, commutator, magnus, reduce_word
from .steering import flips


def independent():
    _, scheme = next(sources())
    host = tuple(g.factors for g in scheme.terms)
    moves = []
    used = set()
    for slots, trial in flips(host):
        if not used.intersection(slots):
            moves.append((slots, tuple(trial[i] for i in slots)))
            used.update(slots)
            if len(moves) == 4:
                break
    if len(moves) != 4:
        raise ArithmeticError("need four independent shears")
    states = {0: host}
    for path in permutations(range(4)):
        s, current = 0, host
        for i in path:
            s |= 1 << i
            current = _install(current, *moves[i])
            if states.setdefault(s, current) != current:
                raise ArithmeticError("order dependence")
    for trial in states.values():
        checked_scheme(scheme, trial)
    return moves, len(states)


def swap(order, i):
    return order[:i] + (order[i + 1], order[i]) + order[i + 2 :]


def boundaries():
    """Contract a BFS tree. Orient all polygon boundaries coherently."""
    vertices = list(permutations(range(4)))
    tree, edges, faces = set(), set(), {}
    visited = {vertices[0]}
    queue = deque(visited)
    while queue:
        v = queue.popleft()
        for i in range(3):
            w = swap(v, i)
            edge = tuple(sorted((v, w)))
            edges.add(edge)
            if w not in visited:
                visited.add(w)
                tree.add(edge)
                queue.append(w)
        for i, j in combinations(range(3), 2):
            loop = [v]
            for k in (i, j) * (2 if j - i == 2 else 3):
                loop.append(swap(loop[-1], k))
            if loop[-1] != v:
                raise ArithmeticError("open polygon")
            faces.setdefault(tuple(sorted(loop[:-1])), loop)
    loops = list(faces.values())
    orientation = {}
    pending = list(range(len(loops)))
    while pending:
        for index in pending:
            loop = loops[index]
            pairs = list(zip(loop, loop[1:]))
            if orientation and not any(
                (x, y) in orientation or (y, x) in orientation for x, y in pairs
            ):
                continue
            if any(e in orientation for e in pairs):
                loop.reverse()
            for e in zip(loop, loop[1:]):
                if e in orientation:
                    raise ArithmeticError("incoherent orientation")
                orientation[e] = index
            pending.remove(index)
            break
        else:
            raise ArithmeticError("disconnected dual")
    if len(orientation) != 2 * len(edges):
        raise ArithmeticError("unpaired edge")
    ids = {e: i + 1 for i, e in enumerate(sorted(edges - tree))}
    words = []
    for loop in loops:
        w = tuple(
            (1 if x < y else -1) * ids[tuple(sorted((x, y)))]
            for x, y in zip(loop, loop[1:])
            if tuple(sorted((x, y))) in ids
        )
        words.append(reduce_word(w))
    # Each non-tree edge occurs twice with opposite signs. The dual
    # incidence has rank 13, hence these edges form a dual spanning tree.
    cols = [sum(1 << (abs(x) - 1) for x in w) for w in words]
    if len(basis(cols)) != len(ids) or Counter(x for w in words for x in w) != Counter(
        s * i for s in (-1, 1) for i in ids.values()
    ):
        raise ArithmeticError("lost dual tree")
    return vertices, sorted(edges), loops, words


def panel(evidence=None):
    moves, states = independent()
    vertices, edges, loops, words = boundaries()
    changes = {}
    for c in (603, 813):
        masks = quad_masks(c)
        tally = Counter()
        for v, w in edges:
            start, end = owners(masks, v), owners(masks, w)
            k = next(i for i in range(4) if v[i] != w[i])
            a, b = v[k : k + 2]
            moved = start[a] & masks[b]
            expected = list(start)
            expected[a] ^= moved
            expected[b] |= moved
            if tuple(expected) != end:
                raise ArithmeticError("incorrect owner transport")
            tally[moved.bit_count()] += 1
        changes[c] = tally
    # Replace each marked Work2 chord by a based polygon (tree access paths suppressed).
    paths = _paths(evidence)
    attach = [
        dict(transport=p["transport"], generator=p["generator"], polygon=loop, word=w)
        for p, loop, w in zip(paths, loops, words, strict=True)
    ]
    total = sum(words, ())
    series = magnus(total, 2)
    if any(len(w) == 1 for w in series):
        raise ArithmeticError("expected closed abelian chain")
    example = commutator(words[0], words[1])
    return dict(
        shears=moves,
        subsets=states,
        vertices=len(vertices),
        edges=len(edges),
        verified=evidence is not None,
        attachment=attach,
        transfers=changes,
        sum_word_degree_two=sum(len(w) == 2 for w in series),
        commutator=example,
        ordered_pairs=[(w, n) for w, n in magnus(example, 2).items() if w],
    )

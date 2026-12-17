"""Based Work2 paths, marked attaching words, lifted cube boundaries and ordered series."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from .grafts import endpoint
from .pascal import order_marks
from .pascal_routes import (CENTRE, CHOSEN_CHORDS, contract, flow, matching,
                            verify_evidence, work2_loops)

ZERO = (0, 0, 0, 0)


def inverse(word):
    return tuple(-x for x in reversed(word))


def reduce_word(word):
    stack = []
    for x in word:
        if not x:
            raise ValueError("use nonzero signed generators")
        if stack and stack[-1] == -x:
            stack.pop()
        else:
            stack.append(x)
    return tuple(stack)


def commutator(x, y):
    return x + y + inverse(x) + inverse(y)


def magnus(word, degree):
    """Truncate the noncommuting series g_i -> 1 + X_i, g_i^-1 -> 1-X_i+... ."""
    series = {(): 1}
    for x in word:
        if not x:
            raise ValueError("zero generator")
        result = Counter()
        for w, c in series.items():
            cap = degree-len(w) if x < 0 else min(1, degree-len(w))
            for i in range(cap+1):
                result[w+(abs(x)-1,)*i] += c*((-1)**i if x < 0 else 1)
        series = {w: c for w, c in result.items() if c}
    return series


def _shift(point, i, step=1):
    return tuple(t + step*(j == i) for j, t in enumerate(point))


def lifted_path(word):
    """Left deck coordinates. The ten stationary edges have their own labels."""
    vertex, edges = ZERO, Counter()
    for x in word:
        i = abs(x)-1
        if not 0 <= i < 14:
            raise ValueError("generator outside marked graph")
        if x < 0:
            vertex = _shift(vertex, i, -1)
        edges[vertex, (i,)] += 1 if x > 0 else -1
        if x > 0:
            vertex = _shift(vertex, i)
    return vertex, {k: v for k, v in edges.items() if v}


def boundary(chain):
    """An oriented cubical boundary on the four retained directions."""
    result = Counter()
    for (pos, axes), c in chain.items():
        for j, i in enumerate(axes):
            rest = axes[:j]+axes[j+1:]
            result[_shift(pos, i), rest] += (-1)**j*c
            result[pos, rest] -= (-1)**j*c
    return {k: v for k, v in result.items() if v}


def subdivide(chain):
    """Three native edges per meridian, in the integer cover before periodic reduction."""
    out = Counter()
    for (pos, axes), c in chain.items():
        for offset in product(range(3), repeat=len(axes)):
            p = tuple(3*x for x in pos)
            for i, t in zip(axes, offset):
                p = _shift(p, i, t)
            out[p, axes] += c
    return {k: v for k, v in out.items() if v}


def _read(path, chords):
    indexed = {edge: i+1 for i, edge in enumerate(chords)}
    return reduce_word(indexed[min(i, j), max(i, j)]*(1 if i < j else -1)
                       for i, j in zip(path, path[1:]) if (min(i, j), max(i, j)) in indexed)


def _paths(evidence):
    loops = work2_loops()
    edges = sorted(set().union(*(flow(w) for w in loops.values())))
    chords = order_marks(edges+[(j, i) for i, j in edges])
    tree = [i for i, e in enumerate(edges) if e not in chords]
    if len(tree) != 40 or tuple(edges.index(e) for e in chords[:4]) != CHOSEN_CHORDS:
        raise ArithmeticError("wrong tree")
    if evidence is not None:
        verify_evidence(evidence)
        blob = (Path(evidence)/"Work2-actual-free-attachment-v1.json").read_bytes()
        if sha256(blob).hexdigest() != "5257bac2bf03816857c14ac6cc06278106f3efb38310ce65cc7da0f3062aad87":
            raise ValueError("unknown relative attachment")
        archive = json.loads(blob)
        expected = sorted(tuple(sorted((edges.index(e), c) for e, c in flow(w).items()))
                          for w in loops.values())
        columns = archive["actual_relative_chain"]["filler_boundary_columns"]
        actual = sorted(tuple(map(tuple, col)) for col in columns)
        if archive["tree_face_indices"] != tree or actual != expected:
            raise ArithmeticError("attachment or tree mismatch")
    triangles = matching()
    chosen, data = {}, []
    for label, w in loops.items():
        based = (CENTRE,)+w
        letters = _read(based, chords)
        if len(letters) != 1 or letters[0] <= 0:
            raise ArithmeticError("packet is not a positive chord generator")
        g = letters[0]
        if g in chosen:
            raise ArithmeticError("repeated generator")
        chosen[g] = label
        collapsed = contract(based)
        if collapsed[:2] != (CENTRE, CENTRE) or collapsed[2:] != w[1:]:
            raise ArithmeticError("incorrect contracted path")
        # A section replaces the first outward edge by the path through
        # the collapsed star. The surviving private edge records this letter.
        section = (CENTRE, w[0])+collapsed[2:]
        if section != based:
            raise ArithmeticError("path inverse failed")
        tri = triangles[label]
        root, a, b = tri.rooted({0, 1})
        data.append(dict(generator=g, transport=label, path=based,
                         triangle=(root, a, b, root), output=tri.output, recipe=tri.recipe))
    if sorted(chosen) != list(range(1, 15)):
        raise ArithmeticError("missing generator")
    return sorted(data, key=lambda x: x["generator"])


def _ordered_observation(word, degree):
    series = magnus(word, degree)
    if any(0 < len(w) < degree for w in series):
        raise ArithmeticError("unexpected lower term")
    folded, tagged = Counter(), Counter()
    for w, c in series.items():
        if w:
            folded[endpoint(4, w, (1,)*degree)] += c
            tagged[endpoint(4, w, tuple(1 << i for i in range(degree)))] += c
    if any(folded.values()) or not any(tagged.values()):
        raise ArithmeticError("failed order detector")
    # Detection on this support can cost less height than decoding every word.
    for height in range(degree, 2**degree):
        successes = []
        for cuts in combinations(range(1, height), degree-1):
            weights = tuple(b-a for a, b in zip((0,)+cuts, cuts+(height,)))
            values = Counter()
            for w, c in series.items():
                if w:
                    values[endpoint(4, w, weights)] += c
            if any(values.values()):
                successes.append(weights)
        if successes:
            return dict(word=word, degree=degree, sites=[(a, x) for a, x in tagged.items() if x],
                        minimum=height, choices=successes)
    raise ArithmeticError("no separating substitution")


def compare(evidence=None):
    paths = _paths(evidence)
    # The all-disks receiver and the four-meridian receiver use different relations.
    for i in range(5, 15):
        if lifted_path((i,)) != (ZERO, {(ZERO, (i-1,)): 1}):
            raise ArithmeticError("stationary label lost")
    relations = []
    for i, j in combinations(range(4), 2):
        word = commutator((i+1,), (j+1,))
        end, chain = lifted_path(word)
        cell = boundary({(ZERO, (i, j)): 1})
        if end != ZERO or chain != cell or boundary(chain) or not reduce_word(word):
            raise ArithmeticError("incorrect commutator attachment")
        tiled = subdivide({(ZERO, (i, j)): 1})
        if len(tiled) != 9 or boundary(tiled) != subdivide(chain):
            raise ArithmeticError("native square boundary mismatch")
        relations.append(_ordered_observation(word, 2))
    spheres = []
    for size in (3, 4):
        for axes in combinations(range(4), size):
            chain = boundary({(ZERO, axes): 1})
            augmented = Counter()
            for (_, face), sign in chain.items():
                augmented[face] += sign
            if len(chain) != 2*size or any(augmented.values()) or boundary(chain):
                raise ArithmeticError("incorrect higher boundary")
            # At size four only its boundary belongs to the three-skeleton.
            tiled = subdivide(chain)
            if boundary(tiled) or len(tiled) != 2*size*3**(size-1):
                raise ArithmeticError("lifted subdivision lost a face")
            spheres.append(dict(axes=axes, native_faces=len(tiled),
                                faces=[(p, f, c) for (p, f), c in chain.items()]))
    deep = commutator(commutator((1,), (2,)), commutator((3,), (4,)))
    if not reduce_word(deep) or lifted_path(deep) != (ZERO, {}):
        raise ArithmeticError("unexpected lifted edge chain")
    return dict(paths=paths, relations=relations, spheres=spheres,
                deep=_ordered_observation(deep, 4), verified=evidence is not None)

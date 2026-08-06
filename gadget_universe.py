#!/usr/bin/env python3
"""
gadget_universe.py -- shared universe construction + short-syzygy enumeration.

Centralises the code previously copy-pasted across uniform_search.py,
verify_review.py and syzygy_graph.py, and persists the short-syzygy toggle
vectors so the guided beam (plan-1.md Step 5) can consume them without
recomputing 34 500 syzygies each run.

Public API:
  pop, forms, build_universe          (universe construction)
  gf2_rank                            (GF(2) Gaussian elimination over bit-vecs)
  pairs_by_xor                        (meet-in-the-middle helper)
  enumerate_short_syzygies            (deduplicated wt-3/wt-4 sets; wt-2 = 0)
  syzygy_toggle_vectors               (sets -> bit-packed ints, one per syzygy)
  save_syzygies / load_syzygies       (JSON persistence of toggle vectors)

Note: gadget_group.py is intentionally NOT migrated here -- it operates on the
36-point cube-orbit universe (named keys, augmented-column elimination), a
different object from the support-capped U_n universes.
"""
import itertools, json

pop = getattr(int, "bit_count", None) or (lambda x: bin(x).count("1"))


# ----------------------------------------------------------- universe

def forms(entries, cap=2):
    out = []
    for s in range(1, cap + 1):
        out.extend(itertools.combinations(entries, s))
    return [frozenset(f) for f in out]


def build_universe(n, cap=2):
    EA = [(i, j) for i in range(n) for j in range(n)]
    EB = [(j, k) for j in range(n) for k in range(n)]
    EC = [(i, k) for i in range(n) for k in range(n)]
    FA, FB, FC = forms(EA, cap), forms(EB, cap), forms(EC, cap)
    naive, gadgets = [], []
    for fa in FA:
        for fb in FB:
            for fc in FC:
                gadgets.append((fa, fb, fc))
                if len(fa) == len(fb) == len(fc) == 1:
                    (i, j), (jj, k), (ii, kk) = next(iter(fa)), next(iter(fb)), next(iter(fc))
                    if j == jj and i == ii and k == kk:
                        naive.append(len(gadgets) - 1)
    N2 = n * n
    def pos(a, b, c):
        ia, ib, ic = a[0] * n + a[1], b[0] * n + b[1], c[0] * n + c[1]
        return ia * N2 * N2 + ib * N2 + ic
    masks = []
    for fa, fb, fc in gadgets:
        m = 0
        for a in fa:
            for b in fb:
                for c in fc:
                    m ^= 1 << pos(a, b, c)
        masks.append(m)
    goal = 0
    for g in naive:
        goal ^= masks[g]
    assert len(naive) == n ** 3, (len(naive), n ** 3)
    return gadgets, masks, goal, naive, FA, FB, FC


# ----------------------------------------------------------- GF(2) linear alg

def gf2_rank(vecs):
    """Rank of a set of bit-packed GF(2) vectors (bit j = coordinate j)."""
    basis = {}
    for v in vecs:
        x = v
        while x:
            hb = x.bit_length() - 1
            if hb in basis:
                x ^= basis[hb]
            else:
                basis[hb] = x
                break
    return len(basis)


def gadget_span_basis(masks, dimT):
    """Reduced GF(2) basis (dict highest-bit -> vector) of im eps = span{eps(g)},
    capped at dimT vectors. Canonical Step-2 routine; replaces the triplicated
    `coord_rows + gf2_rank` block. Column rank = row rank, so reducing the masks
    directly yields rank(im eps)."""
    basis = {}
    for m in masks:
        x = m
        while x:
            hb = x.bit_length() - 1
            if hb in basis:
                x ^= basis[hb]
            else:
                basis[hb] = x
                if len(basis) == dimT:
                    return basis
                break
    return basis


def reduce_vec(target, basis):
    """Reduce a bit-packed vector against a GF(2) basis; residual is 0 iff the
    vector lies in the span (reachability / membership test for Steps 2/3/5)."""
    x = target
    while x:
        hb = x.bit_length() - 1
        if hb in basis:
            x ^= basis[hb]
        else:
            break
    return x


def gadget_span_rank(masks, dimT):
    """rank(im eps) = dim span{eps(g)}, capped at dimT."""
    return len(gadget_span_basis(masks, dimT))


def sufficiency_certificate(masks, dimT):
    """Universe-sufficiency certificate (plan-1.md Step 2 / Tool B).

    Returns (rank_im_eps, syzygy_dim, ker_eps_star_dim, sufficient) where
        rank_im_eps    = dim span{eps(g)}            = dim im eps
        syzygy_dim     = |U| - rank_im_eps            = dim ker eps
        ker_eps_star_dim = dimT - rank_im_eps         = dim (im eps)^perp
        sufficient     = (rank_im_eps == dimT)        iff every target is reachable.
    """
    r = gadget_span_rank(masks, dimT)
    return r, len(masks) - r, dimT - r, r == dimT


def pairs_by_xor(masks):
    """xor-value -> list of unordered index pairs (a,b), a<b, masks[a]^masks[b]==xor."""
    pbx = {}
    for a in range(len(masks)):
        ma = masks[a]
        for b in range(a + 1, len(masks)):
            pbx.setdefault(ma ^ masks[b], []).append((a, b))
    return pbx


def enumerate_short_syzygies(masks, max_weight=4):
    """Deduplicated short syzygies as frozensets of gadget indices.

    weight 2 is impossible (eps injective on rank-1 box products), so the
    smallest syzygy has weight 3. Returns {weight: [frozenset,...]} sorted
    deterministically. Each syzygy is counted ONCE (unordered set).
    """
    N = len(masks)
    mask_to_g = {masks[g]: g for g in range(N)}
    pbx = pairs_by_xor(masks)
    out = {}
    s3 = set()
    for x, prs in pbx.items():
        if x in mask_to_g:
            c = mask_to_g[x]
            for (a, b) in prs:
                if c != a and c != b:
                    s3.add(frozenset((a, b, c)))
    out[3] = sorted(s3, key=lambda s: tuple(sorted(s)))
    if max_weight >= 4:
        s4 = set()
        for x, prs in pbx.items():
            for i in range(len(prs)):
                a, b = prs[i]
                for j in range(i + 1, len(prs)):
                    c, d = prs[j]
                    if len({a, b, c, d}) == 4:
                        s4.add(frozenset((a, b, c, d)))
        out[4] = sorted(s4, key=lambda s: tuple(sorted(s)))
    return out


def syzygy_toggle_vectors(syz_sets):
    """frozenset syzygies -> bit-packed toggle vectors (one int per syzygy)."""
    return [sum(1 << g for g in s) for s in syz_sets]


# ----------------------------------------------------------- persistence

def save_syzygies(path, syz_by_weight):
    """Persist {weight: [frozenset,...]} as compact index-lists
    {weight: [[idx,...],...]} (one inner list per syzygy, sorted)."""
    serial = {str(w): [sorted(s) for s in sets]
              for w, sets in syz_by_weight.items()}
    with open(path, "w") as f:
        json.dump(serial, f)


def load_syzygies(path):
    """Load back as {weight: [(idx,...), ...]}; bit-pack with syzygy_toggle_vectors."""
    with open(path) as f:
        serial = json.load(f)
    return {int(w): [tuple(s) for s in sets] for w, sets in serial.items()}


if __name__ == "__main__":
    # smoke test + reproduce the plan-1.md sec.3.1 ground-truth table (dedup'd)
    gadgets, masks, goal, naive, *_ = build_universe(2, cap=2)
    N = len(masks)
    syz = enumerate_short_syzygies(masks, max_weight=4)
    injective = len(set(masks)) == N
    syz_vecs = syzygy_toggle_vectors(syz[3]) + syzygy_toggle_vectors(syz[4])
    span_short = gf2_rank(syz_vecs)
    rank_span = gadget_span_rank(masks, 64)
    print(f"|U|={N}  injective={injective}  wt-3={len(syz[3])}  wt-4={len(syz[4])}")
    print(f"span(wt<=4)={span_short}  dim S={N-rank_span}  full={span_short==N-rank_span}")
    print(f"rank(im eps)={rank_span}/64  dim ker eps*={64-rank_span}")

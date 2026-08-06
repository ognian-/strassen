#!/usr/bin/env python3
"""
knot_invariants.py -- knot-theoretic invariants of gadget decompositions [Comp].

  A. GOERITZ / LINKING FORM of an algorithm: L[i,j] = pop(m_i & m_j) (shared
     faces; diagonal = self-framing |m_i|).  Invariants: det, elementary
     divisors (gcd chain of k-minors), GF(2)-rank (alternating part).
  B. MULTIPLICATIVITY under Kronecker composition sec.6: verified on
     Strassen^(x)2 (49 gadgets); det multiplies like knot determinants.
  C. GORDIAN DISTANCE of d* in short-syzygy generators: monotone-descent
     random-restart upper bound (exact minimum = decoding, as hard as rank).
  D. APEX-PROJECTION WEIGHT SYSTEM: K_{3,3} layer = hexagon + 3 diameters =
     3-diameter chord diagram; gl_n weight system = contraction of <n,n,n>'s.
  E. WIDTH: treewidth of K_{n,n} layers (bridge-width analogue) = n [Comp 3,3].
"""
import itertools, math, random
from gadget_universe import build_universe, pop, load_syzygies, syzygy_toggle_vectors

gadgets, masks, goal, naive, *_ = build_universe(2, cap=2)
from isd_decode import stras_idx, decode_w7_goalsparse
leaders = sorted((frozenset(s) for s in decode_w7_goalsparse()), key=lambda s: tuple(sorted(s)))

def det_bareiss(M):
    A = [row[:] for row in M]; n = len(A); sign = 1; prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            p = next((r for r in range(k + 1, n) if A[r][k]), None)
            if p is None: return 0
            A[k], A[p] = A[p], A[k]; sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]

def minors_gcd(M, k):
    n = len(M); g = 0
    for rows in itertools.combinations(range(n), k):
        for cols in itertools.combinations(range(n), k):
            g = math.gcd(g, det_bareiss([[M[i][j] for j in cols] for i in rows]))
            if g == 1: return 1
    return g

def elem_divisors(M):
    n = len(M); prev, out = 1, []
    for k in range(1, n + 1):
        d = minors_gcd(M, k)
        out.append(d // prev if d else 0); prev = d if d else prev
    return out

def gf2_rank(rows):
    basis = {}
    for v in rows:
        x = v
        while x:
            hb = x.bit_length() - 1
            if hb in basis: x ^= basis[hb]
            else: basis[hb] = x; break
    return len(basis)

def linking_matrix(S):
    S = list(S)
    return [[pop(masks[a] & masks[b]) for b in S] for a in S]

print("=" * 74)
print("A. LINKING FORMS")
print("=" * 74)
Ln = linking_matrix(naive)
Ls = linking_matrix(stras_idx)
print(f"  naive (unlink):   det={det_bareiss(Ln)} (identity; all pairs unlinked)")
print(f"  Strassen:         L = diag(8,4,...,4) + adjacency(W7 hub-first):")
for r in Ls: print("   ", r)
ds = det_bareiss(Ls)
print(f"  det L(Strassen) = {ds}   elementary divisors {elem_divisors(Ls)}")
gf2 = gf2_rank([sum((Ls[i][j] & 1) << j for j in range(7)) for i in range(7)])
print(f"  GF(2)-rank of L mod 2 = {gf2}/7  (diagonal is even -> mod 2 form is alternating)")

inv = []
for l in leaders:
    Ll = linking_matrix(sorted(l))
    inv.append((det_bareiss(Ll), tuple(elem_divisors(Ll))))
print(f"  isotropy-invariance on 4 leaders: {len(set(inv)) == 1}  (det/divisors identical)")

print()
print("=" * 74)
print("B. KRONECKER MULTIPLICATIVITY")
print("=" * 74)
def compose_mask(g, h):
    mg, mh, out = masks[g], masks[h], 0
    b = mh
    while b:
        lb = b & (-b); j = lb.bit_length() - 1; b ^= lb
        a = mg
        while a:
            la = a & (-a); i = la.bit_length() - 1; a ^= la
            out ^= 1 << (i * 64 + j)
    return out

S2 = [(g, h) for g in stras_idx for h in stras_idx]
M2m = {p: compose_mask(*p) for p in S2}
bad = sum(pop(M2m[p] & M2m[q]) != pop(masks[p[0]] & masks[q[0]]) * pop(masks[p[1]] & masks[q[1]])
          for p, q in itertools.combinations_with_replacement(S2, 2))
print(f"  omega((g1,h1),(g2,h2)) = omega(g1,g2)*omega(h1,h2) on all 1275 pairs: {'OK' if not bad else f'{bad} FAIL'}")
D2 = [[pop(M2m[p] & M2m[q]) for q in S2] for p in S2]
det2 = det_bareiss(D2)
print(f"  det L(Strass^2) = {det2}  vs  det(L)^(7+7) = {ds**14}   match={det2 == ds**14}")

print()
print("=" * 74)
print("C. GORDIAN DISTANCE u(d*) : short-syzygy word length naive->Strassen")
print("=" * 74)
syz = load_syzygies("u2_syzygies_w4.json")
tv = syzygy_toggle_vectors(syz.get(3, [])) + syzygy_toggle_vectors(syz.get(4, []))
dstar = sum(1 << g for g in naive) ^ sum(1 << g for g in stras_idx)
random.seed(7)
best = None
for trial in range(4000):
    s, steps = dstar, 0
    while s and steps < 20:
        w = pop(s)
        improving = [t for t in random.sample(tv, 1500) if pop(s ^ t) < w]
        if not improving: break
        s ^= random.choice(improving); steps += 1
    if s == 0 and (best is None or steps < best): best = steps
print(f"  monotone-descent upper bound:  u(d*) <= {best}  moves (basis-atom bound was 25)")

print()
print("=" * 74)
print("D. APEX-PROJECTION CHORD DIAGRAM (K_{3,3} layer) = gl_n weight system")
print("=" * 74)
def W_brute2(n):
    U = {}
    for a in range(n):
        for b in range(n):
            M = [[0]*n for _ in range(n)]; M[a][b] = 1; U[(a,b)] = M
    tot = 0
    for a, b, c, d, e, f in itertools.product(range(n), repeat=6):
        # tr(e_ab e_cd e_ef e_ba e_dc e_fe): nonzero requires b=c,d=e,f=b,a=d,c=f;
        # then product = e_{a,a}, trace = 1
        if b==c and d==e and f==b and a==d and c==f:
            tot += 1
    return tot
print(f"  delta-contraction counts: W(n) = #{{(a,b) free}} = n^2;  brute check: " +
      ", ".join(f"n={n}: {W_brute2(n)} == {n*n}" for n in (2, 3, 4)))

print()
print("=" * 74)
print("E. LAYER WIDTH: treewidth of K_{n,n}")
print("=" * 74)
def tw_bruteforce(n):
    V = [('A', i) for i in range(n)] + [('B', j) for j in range(n)]
    E = {frozenset((a, b)) for a in V if a[0]=='A' for b in V if b[0]=='B'}
    best = 2*n
    for order in itertools.permutations(V):
        remaining, nbrs = set(V), {v: set() for v in V}
        for e in E: nbrs[tuple(e)[0]].add(tuple(e)[1]); nbrs[tuple(e)[1]].add(tuple(e)[0])
        w = 0
        for v in order:
            bag = nbrs[v] & remaining
            w = max(w, len(bag))
            remaining.discard(v)
            for u, x in itertools.combinations(bag, 2):
                nbrs[u].add(x); nbrs[x].add(u)
        best = min(best, w)
    return best
print(f"  tw(K_2,2) = {tw_bruteforce(2)},  tw(K_3,3) = {tw_bruteforce(3)}   (tw(K_n,n)=n)")

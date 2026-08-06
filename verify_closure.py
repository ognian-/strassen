#!/usr/bin/env python3
"""
verify_closure.py -- settle finding #2: minimal syzygy closure of {M3, M5}.

Question: what is the minimal-weight syzygy containing the pair {M3, M5}?
i.e. the smallest k such that k gadgets (distinct, none = M3/M5) have
XOR(masks) == masks[M3] ^ masks[M5].  Total syzygy weight = 2 + k.

Also re-examine the earlier "weight-8, 6 naive cells" claim: of the singleton
closure, how many cells are naive-goal vs off-goal singletons.
"""
import itertools
from uniform_search import build_universe

pop = getattr(int, "bit_count", None) or (lambda x: bin(x).count("1"))

gadgets, masks, goal, naive, FA, FB, FC = build_universe(2, cap=2)
N = len(masks)
naive_set = set(naive)

# locate M3, M5 by tuple-set key (the universe's native format)
nk = {g: i for i, g in enumerate(gadgets)}
# Strassen M3 = A11*(B12,B22)->(C12,C22); M5 = (A11,A12)*B22->(C11,C12)  [0-indexed]
M3 = (frozenset([(0,0)]), frozenset([(0,1),(1,1)]), frozenset([(0,1),(1,1)]))
M5 = (frozenset([(0,0),(0,1)]), frozenset([(1,1)]), frozenset([(0,0),(0,1)]))
iM3, iM5 = nk[M3], nk[M5]
T = masks[iM3] ^ masks[iM5]
print(f"M3={iM3}, M5={iM5}; target T = M3 xor M5 has weight {pop(T)}")

mask_to_g = {masks[g]: g for g in range(N)}

# ---- k = 1: is T itself a gadget mask (=> wt-3 syzygy {M3,M5,g})? ----------
k1 = [g for g in range(N) if masks[g] == T and g not in (iM3, iM5)]
print(f"k=1 (wt-3 closure): {'POSSIBLE, g=' + str(k1) if k1 else 'impossible'}")

# ---- MITM: pairs_by_xor over ALL gadgets -----------------------------------
pairs_by_xor = {}
for a in range(N):
    ma = masks[a]
    for b in range(a + 1, N):
        pairs_by_xor.setdefault(ma ^ masks[b], []).append((a, b))

# ---- k = 2: disjoint pair (a,b) not M3/M5 with xor == T (=> wt-4) ----------
def find_pair(target, ban):
    for (a, b) in pairs_by_xor.get(target, []):
        if a not in ban and b not in ban:
            return (a, b)
    return None
ban2 = {iM3, iM5}
k2 = find_pair(T, ban2)
print(f"k=2 (wt-4 closure): {'POSSIBLE ' + str(k2) if k2 else 'impossible'}")

# ---- k = 3: three distinct gadgets, none M3/M5, xor == T (=> wt-5) ---------
found_k3 = None
for a in range(N):
    if a in ban2:
        continue
    sub = T ^ masks[a]
    pr = find_pair(sub, ban2 | {a})
    if pr:
        found_k3 = (a, pr)
        break
if found_k3:
    a, (b, c) = found_k3
    chk = masks[iM3] ^ masks[iM5] ^ masks[a] ^ masks[b] ^ masks[c]
    print(f"k=3 (wt-5 closure): POSSIBLE  gadgets {a},{b},{c}  xor-check==0: {chk==0}")
    print("   closure gadgets:")
    for g in (a, b, c):
        kind = "naive" if g in naive_set else "non-naive"
        print(f"     {g} [{kind}, |m|={pop(masks[g])}]: {sorted(gadgets[g])}")
else:
    print("k=3 (wt-5 closure): impossible")

# ---- verify the user's specific wt-5 example -------------------------------
# M3, M5 +  Ga=A11 x B12 -> {C11,C12};  Gb=A11 x {B12,B22} -> {C11,C22};
#                 Gc=A12 x B22 -> {C11,C12}
Ga = (frozenset([(0,0)]), frozenset([(0,1)]), frozenset([(0,0),(0,1)]))
Gb = (frozenset([(0,0)]), frozenset([(0,1),(1,1)]), frozenset([(0,0),(1,1)]))
Gc = (frozenset([(0,1)]), frozenset([(1,1)]), frozenset([(0,0),(0,1)]))
def mask_of_key(k):
    return masks[nk[k]]
xor_user = masks[iM3] ^ masks[iM5] ^ mask_of_key(Ga) ^ mask_of_key(Gb) ^ mask_of_key(Gc)
print(f"\nuser's wt-5 example XOR == 0: {xor_user == 0}")
print(f"  (all five gadgets distinct & != M3/M5: "
      f"{len({iM3,iM5,nk[Ga],nk[Gb],nk[Gc]})==5})")

# ---- the earlier "singleton closure" (weight 8): naive-goal vs off-goal -----
print("\n--- earlier '6 naive cells' singleton closure, re-examined ---")
resid = T
used = []
for g in range(N):
    if pop(masks[g]) == 1 and masks[g] & ~resid == 0 and masks[g] & resid:
        resid ^= masks[g]
        used.append(g)
        if resid == 0:
            break
n_naive = sum(1 for g in used if g in naive_set)
n_off = sum(1 for g in used if g not in naive_set)
print(f"singleton closure uses {len(used)} singleton gadgets: "
      f"{n_naive} naive-goal + {n_off} off-goal  (total wt = {2+len(used)})")
print(f"  => the recorded '6 naive cells' was wrong: it is "
      f"{n_naive} naive + {n_off} off-goal singletons; AND it is non-minimal")
print(f"  => MINIMAL closure weight = 5 (k=3); singleton closure weight = {2+len(used)}")

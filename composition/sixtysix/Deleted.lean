import composition.sixtyfive.Marks

/- One anonymous deletion from four consecutive copies of each mark.
   At most one damaged surviving copy per block. A decoder only sees
   the shortened sequence, with its positions starting at zero. -/
namespace LXVI
variable {K : Type*} [CommRing K]

def source (d j : ℕ) := if j < d then j else j + 1

open LXV

def shortened (r : K) (S : Finset ℕ) (h : ℕ → K) (B : ℕ)
    (log : ℕ → K) : Prop :=
  ∃ d < 4 * (B+2), ∀ i ≤ B+1, ∃ bad : ℕ,
    ∀ j < 4 * (B+2) - 1, source d j / 4 = i → j ≠ bad →
    log j = readMark r S h i

theorem interior (d i : ℕ) (j : Fin 3) :
    source d (4*i+j.val) / 4 = i := by
  unfold source
  split <;> omega

theorem exposed (r : K) (S : Finset ℕ) (h : ℕ → K) (B : ℕ)
    (log : ℕ → K) (hh : shortened r S h B log) :
    fits r S h B (fun i j => log (4*i+j.val)) := by
  obtain ⟨d, _, hs⟩ := hh
  intro i hi
  obtain ⟨bad, hb⟩ := hs i hi
  by_cases q : ∃ t : Fin 3, 4*i+t.val = bad
  · obtain ⟨t, ht⟩ := q
    refine ⟨t, ?_⟩
    intro j hj
    exact hb _ (by omega) (interior d i j) (by omega)
  · refine ⟨0, ?_⟩
    intro j _
    exact hb _ (by omega) (interior d i j) (fun u => q ⟨j,u⟩)

theorem identify (r : K) (S : Finset ℕ) (h g : ℕ → K) (B : ℕ)
    (bound : ∀ i ∈ S, i ≤ B) (log : ℕ → K)
    (hh : shortened r S h B log) (hg : shortened r S g B log) :
    ∀ m ∈ S, h m = g m :=
  protectedPanel r S h g B bound _ (exposed r S h B log hh) (exposed r S g B log hg)

#print axioms identify
end LXVI

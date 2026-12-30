import GaussianModel.AllRanks.Toric.Chow

/- Finite support-function identities in the actual Chow ring of gln.
   No use of the challenge stubs. The top normalization is explicit. -/
set_option autoImplicit false
set_option maxHeartbeats 1300000
noncomputable section

namespace LVII.Support

open Grand Grand.Chow Finset

private theorem next_pair {R : Type} [CommRing R] (x y : R) (k : ℕ) :
    x^(k+2)+y^(k+2) =
    (x+y)*(x^(k+1)+y^(k+1)) - (x*y)*(x^k+y^k) := by
  ring

variable {E : Type} [AddCommGroup E]

/-- Every power is a valuation on toric divisors, before applying a number. -/
theorem cut {A B : Val E → ℝ} (a : IsToric A) (b : IsToric B) (k : ℕ) :
    of (A ⊔ B)^k + of (A ⊓ B)^k = of A^k + of B^k := by
  have add : of (A ⊔ B) + of (A ⊓ B) = of A + of B := by
    rw [← of_add (a.sup b) (a.inf b), ← of_add a b]
    congr 1
    ext G
    rcases le_total (A G) (B G) with h | h <;> simp [h,add_comm]
  have sep : (of (A ⊔ B) - of A) * (of (A ⊔ B) - of B) = 0 := by
    rw [← of_sub (a.sup b) a, ← of_sub (a.sup b) b]
    apply of_mul_of_eq_zero
    intro G
    rcases le_total (A G) (B G) with h | h <;> simp [h]
  have mul : of (A ⊔ B) * of (A ⊓ B) = of A * of B := by
    linear_combination of (A ⊔ B) * add - sep
  induction k using Nat.twoStepInduction with
  | zero => simp
  | one => simpa only [pow_one] using add
  | more k hk hs =>
    rw [next_pair, next_pair (of A), hk, hs, add, mul]

variable {d : ℕ} (e : Fin d → E)

def edge (i : Fin d) : Chow E := of (fun G : Val E => max (G (e i)) 0)
def piece (s : Finset (Fin d)) : Chow E := ∏ i ∈ s, edge e i

theorem raise (s : Finset (Fin d)) (i : Fin d) :
    edge e i * piece e s = if i ∈ s then 0 else piece e (insert i s) := by
  unfold piece
  by_cases h : i ∈ s
  · rw [ite_eq_left h, ← mul_prod_erase _ _ h, ← mul_assoc, ← sq,
      show edge e i ^ 2 = 0 from of_posPart_sq (e i), zero_mul]
  · rw [ite_eq_right h, prod_insert h]

theorem incidence (s : Finset (Fin d)) :
    (∑ i, edge e i) * piece e s = ∑ i ∈ sᶜ, piece e (insert i s) := by
  rw [sum_mul]
  simp_rw [raise]
  have hc : sᶜ = univ.filter (fun i => i ∉ s) := by ext; simp
  rw [hc, sum_filter]
  apply sum_congr rfl
  intro i _
  by_cases h : i ∈ s <;> simp [h]

/-- Complementary products recover all square-free coefficients.
    The input is any top functional normalized on the indicated box. -/
theorem dual (Y : Numbers E d) (top : Y.num (piece e univ) = 1)
    (s t : Finset (Fin d)) :
    Y.num (piece e t * piece e sᶜ) = if t = s then 1 else 0 := by
  by_cases h : t ⊆ s
  · have dis : Disjoint t sᶜ := disjoint_compl_right.mono_left h
    unfold piece
    rw [← prod_union dis]
    by_cases h' : t = s
    · subst t
      simpa [piece] using top
    · rw [ite_eq_right h']
      apply Y.prod_eq_zero (fun i => fun G : Val E => max (G (e i)) 0)
      rw [card_union_of_disjoint dis, card_compl, Fintype.card_fin]
      have hlt : #t < #s := card_lt_card (show t ⊂ s from ⟨h,fun k => h' (Subset.antisymm h k)⟩)
      have hd : #s ≤ d := by simpa using card_le_univ s
      omega
  · obtain ⟨i,hi,hs⟩ := not_subset.mp h
    have ne : t ≠ s := fun eq => hs (eq ▸ hi)
    have hc : i ∈ sᶜ := mem_compl.mpr hs
    unfold piece
    rw [ite_eq_right ne, ← mul_prod_erase _ _ hi, ← mul_prod_erase _ _ hc,
      mul_mul_mul_comm, ← sq, show edge e i ^ 2 = 0 from of_posPart_sq (e i)]
    simp

theorem extract (Y : Numbers E d) (top : Y.num (piece e univ) = 1)
    (x : Finset (Fin d) → ℝ) (s : Finset (Fin d)) :
    Y.num ((∑ t, x t • piece e t) * piece e sᶜ) = x s := by
  simp_rw [sum_mul, smul_mul_assoc, map_sum, map_smul, dual e Y top, smul_eq_mul]
  simp

#print axioms cut
#print axioms incidence
#print axioms extract

end LVII.Support

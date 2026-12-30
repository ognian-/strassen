import Moments

open scoped Classical
open SolubleTowers.GroupRingCancellation
namespace LVII.Twists

theorem linear_order {ι : Type} (s : Finset ι) (ζ : ι → ℂˣ) (u : B)
    (h0 : u.coeff 0 = 0)
    (hN : ∀ i ∈ s, u.coeff.support.card < orderOf (ζ i))
    (h : (∏ i ∈ s, (1 - sg (ζ i))) * u = 0) : u = 0 :=
  cancel_support s ζ u h0 (clear_of_order s ζ _ hN) h

/-- Power measurements with the elimination polynomial in the published proof.
    A single label is recovered even if competitors are mutually equal. -/
theorem powers {I : Type} [Fintype I] (i : I) (mu : I → ℂˣ)
    (a b : I → Multiset ℂ) (hc : (a i).card = (b i).card)
    (horder : Clear (Finset.univ.erase i) (fun j => mu j / mu i) (a i).card)
    (h : ∀ k : ℕ, k ≤ (Finset.univ.erase i).card →
         ∑ j, sg (mu j) ^ k * tb (a j) = ∑ j, sg (mu j) ^ k * tb (b j)) :
    a i = b i := by
  let L : I → B := fun j => sg (mu j)
  let Y : I → B := fun j => tb (a j) - tb (b j)
  let v : B := sg ((mu i : ℂ)⁻¹)
  have he (k : ℕ) (hk : k ≤ (Finset.univ.erase i).card) :
      ∑ j, L j ^ k * Y j = 0 := by
    simp only [L, Y, mul_sub, Finset.sum_sub_distrib, sub_eq_zero]
    exact h k hk
  have inv : v * L i = 1 := by
    dsimp only [v,L]
    rw [← map_mul, inv_mul_cancel₀ (mu i).ne_zero, map_one]
  have e := sum_powerset_eq_prod_one_sub_mul i L Y v inv
  have hzero : (∏ j ∈ Finset.univ.erase i, (1 - L j * v)) * Y i = 0 := by
    rw [← e]
    apply Finset.sum_eq_zero
    intro J _
    rw [he _ (Nat.sub_le _ _),mul_zero,smul_zero]
  have coe (j : I) : L j * v = sg ((mu j / mu i : ℂˣ) : ℂ) := by
    dsimp only [L,v]
    rw [← map_mul, div_eq_mul_inv, Units.val_mul, Units.val_inv_eq_inv_val]
  simp only [coe] at hzero
  exact cancel_mass _ _ _ _ hc horder hzero

end LVII.Twists
#print axioms LVII.Twists.powers

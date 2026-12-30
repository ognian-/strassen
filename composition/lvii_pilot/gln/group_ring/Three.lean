import LocalOrder

noncomputable section
open scoped Classical
open SolubleTowers.GroupRingCancellation
namespace LVII.Twists

variable {I : Type} [Fintype I]

def Three (g : I → ℂˣ) (a b : I → Multiset ℂ) : Prop :=
  ∀ l : ℕ, l ≤ 2 →
    ∑ j, sg (g j) ^ l * tb (a j) = ∑ j, sg (g j) ^ l * tb (b j)

/-- Two rival phases suffice for the three readings. Multiplicities are unrestricted. -/
theorem three_moments (g : I → ℂˣ) (a b : I → Multiset ℂ)
    (read : Three g a b) (i : I) (z : ℂˣ)
    (main : g i = z^2) (others : ∀ j, j ≠ i → g j = 1 ∨ g j = z)
    (k : ℕ) (sep : z^(2*k) ≠ 1) : p (a i) k = p (b i) k := by
  let c (j : I) := p (a j) k - p (b j) k
  let x (j : I) := (g j : ℂ) ^ k
  let u := (z : ℂ)^k
  have eq (l : ℕ) (hl : l ≤ 2) : ∑ j, x j ^ l * c j = 0 := by
    simp only [c, x, mul_sub, Finset.sum_sub_distrib, sub_eq_zero]
    simpa only [map_sum,map_mul,map_pow,moment_sg,moment_tb] using
      congrArg (moment k) (read l hl)
  have he : ∑ j, (x j - 1) * (x j - u) * c j = 0 := by
    have e : ∑ j, (x j - 1) * (x j - u) * c j =
        (∑ j, x j ^ 2 * c j) - (1+u) * (∑ j, x j ^ 1 * c j) +
          u * ∑ j, x j ^ 0 * c j := by
      rw [Finset.mul_sum,Finset.mul_sum,← Finset.sum_sub_distrib,← Finset.sum_add_distrib]
      exact Finset.sum_congr rfl fun j _ => by ring
    rw [e,eq 2 le_rfl,eq 1 (by decide),eq 0 (by decide)]
    ring
  rw [Finset.sum_eq_single i (fun j _ hji => by
        rcases others j hji with h|h <;> simp [x,h,u]) (by simp)] at he
  have hs : x i ≠ 1 := by
    intro e
    apply sep
    apply Units.ext
    simpa [x,main,pow_mul] using e
  have ht : x i ≠ u := by
    intro e
    have h : u * u = u := by simpa [x,main,u,pow_two,mul_pow] using e
    have hn : u ≠ 0 := pow_ne_zero k z.ne_zero
    exact hs (e.trans (mul_right_cancel₀ hn (h.trans (one_mul u).symm)))
  exact sub_eq_zero.mp ((mul_eq_zero.mp he).resolve_left
    (mul_ne_zero (sub_ne_zero.mpr hs) (sub_ne_zero.mpr ht)))

theorem three_size (g : I → ℂˣ) (a b : I → Multiset ℂ) (read : Three g a b) :
    ∑ j, (a j).card = ∑ j, (b j).card := by
  have e : ∑ j, ((a j).card : ℂ) = ∑ j, ((b j).card : ℂ) := by
    simpa [map_sum, map_mul, moment_tb, p_zero] using
      congrArg (moment 0) (read 0 (by decide))
  exact_mod_cast e

/-- Only the target size on each side is charged. -/
theorem three (g : I → ℂˣ) (a b : I → Multiset ℂ) (i : I) (z : ℂˣ)
    (main : g i = z^2) (others : ∀ j, j ≠ i → g j = 1 ∨ g j = z)
    (ha : 0 ∉ a i) (hb : 0 ∉ b i)
    (sep : ∀ k : ℕ, 0 < k → k ≤ max (a i).card (b i).card → z^(2*k) ≠ 1)
    (read : Three g a b) : a i = b i := by
  have h (k : ℕ) (hk : 0 < k) := fun hn =>
    three_moments g a b read i z main others k (sep k hk hn)
  have hl := powers_card (a i) (b i) ha (fun k hk hn => h k hk (le_max_of_le_left hn))
  have hr := powers_card (b i) (a i) hb (fun k hk hn => (h k hk (le_max_of_le_right hn)).symm)
  exact determined _ _ (le_antisymm hl hr) (fun k hk hn => h k hk (le_max_of_le_left hn))

theorem three_total (g : I → ℂˣ) (a b : I → Multiset ℂ) (i : I) (z : ℂˣ)
    (main : g i = z^2) (others : ∀ j, j ≠ i → g j = 1 ∨ g j = z)
    (ha : 0 ∉ a i) (hb : 0 ∉ b i)
    (ho : 2 * (∑ j, (a j).card) < orderOf z)
    (read : Three g a b) : a i = b i := by
  refine three g a b i z main others ha hb ?_ read
  intro k hk hn
  have h : max (a i).card (b i).card ≤ ∑ j, (a j).card := by
    refine max_le (Finset.single_le_sum (f := fun j => (a j).card) (by simp)
      (Finset.mem_univ _)) ?_
    rw [three_size g a b read]
    exact Finset.single_le_sum (f := fun j => (b j).card) (by simp) (Finset.mem_univ _)
  exact pow_ne_one_of_lt_orderOf (by omega) ((Nat.mul_le_mul_left 2 (hn.trans h)).trans_lt ho)

end LVII.Twists
#print axioms LVII.Twists.three_total

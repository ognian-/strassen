import Target

noncomputable section
open scoped Classical
open SolubleTowers.GroupRingCancellation
namespace LVII.Twists

/-- Two readings suffice. Only sizes on the given side enter the test.
    The second system is not required to respect either size. -/
theorem two_blocks (a c b d : Multiset ℂ) (z : ℂˣ)
    (ha : 0 ∉ a) (hc : 0 ∉ c) (bound : max a.card c.card < orderOf z)
    (zero : tb a + tb c = tb b + tb d)
    (one : sg z * tb a + tb c = sg z * tb b + tb d) :
    a = b ∧ c = d := by
  have total : a + c = b + d := multisetToGroupRing_inj (by rw [map_add,map_add,zero])
  have size := congrArg Multiset.card total
  rw [Multiset.card_add, Multiset.card_add] at size
  have hm (k : ℕ) (hk : 0 < k) (hn : k ≤ max a.card c.card) :
      p a k = p b k ∧ p c k = p d k := by
    have e := congrArg (moment k) zero
    have f := congrArg (moment k) one
    simp only [map_add, map_mul, moment_sg, moment_tb] at e f
    have nz : (z : ℂ) ^ k ≠ 1 := fun eq =>
      pow_ne_one_of_lt_orderOf hk.ne' (hn.trans_lt bound) (Units.ext (by simpa using eq))
    have step : ((z : ℂ)^k - 1) * (p a k - p b k) = 0 := by
      linear_combination f - e
    have eq := sub_eq_zero.mp ((mul_eq_zero.mp step).resolve_left (sub_ne_zero.mpr nz))
    exact ⟨eq,add_left_cancel (eq ▸ e : p b k + p c k = p b k + p d k)⟩
  have left := powers_card a b ha fun k hk hn => (hm k hk (le_max_of_le_left hn)).1
  have right := powers_card c d hc fun k hk hn => (hm k hk (le_max_of_le_right hn)).2
  exact ⟨determined a b (by omega) fun k hk hn => (hm k hk (le_max_of_le_left hn)).1,
         determined c d (by omega) fun k hk hn => (hm k hk (le_max_of_le_right hn)).2⟩

variable {I : Type} [Fintype I]

def others (a : I → Multiset ℂ) (i : I) := ∑ j ∈ Finset.univ.erase i, a j

theorem two_total (g : I → ℂˣ) (a b : I → Multiset ℂ) (i : I)
    (off : ∀ j, j ≠ i → g j = 1) (ha : ∀ j, 0 ∉ a j)
    (ho : max (a i).card (others a i).card < orderOf (g i))
    (base : ∑ j, tb (a j) = ∑ j, tb (b j))
    (mark : ∑ j, sg (g j) * tb (a j) = ∑ j, sg (g j) * tb (b j)) :
    a i = b i := by
  have split (t : I → Multiset ℂ) (z : I → ℂˣ) (h : ∀ j, j ≠ i → z j = 1) :
      ∑ j, sg (z j) * tb (t j) = sg (z i) * tb (t i) + tb (others t i) := by
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ i),others,map_sum]
    congr 1
    exact Finset.sum_congr rfl fun j hj => by simp [h j (Finset.ne_of_mem_erase hj)]
  have split0 (t : I → Multiset ℂ) :
      ∑ j, tb (t j) = tb (t i) + tb (others t i) := by
    rw [others,map_sum,Finset.add_sum_erase _ (fun j => tb (t j)) (Finset.mem_univ i)]
  rw [split a g off, split b g off] at mark
  rw [split0,split0 b] at base
  have hz : 0 ∉ others a i := by
    intro h
    obtain ⟨j,_,hj⟩ := Multiset.mem_sum.mp h
    exact ha j hj
  exact (two_blocks _ _ _ _ _ (ha i) hz ho base mark).1
end LVII.Twists

#print axioms LVII.Twists.two_blocks
#print axioms LVII.Twists.two_total

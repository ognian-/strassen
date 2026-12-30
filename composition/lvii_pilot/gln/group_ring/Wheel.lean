import MarkOne

noncomputable section
open scoped Classical
open SolubleTowers.GroupRingCancellation
namespace LVII.Twists

def wheel (z : ℂˣ) (m : ℕ) : Multiset ℂ :=
  ∑ k ∈ Finset.range m, ({(z:ℂ)^k} : Multiset ℂ)

theorem wheel_nonzero (z : ℂˣ) (m : ℕ) : 0 ∉ wheel z m := by
  intro h
  obtain ⟨k,_,e⟩ := Multiset.mem_sum.mp h
  exact pow_ne_zero k z.ne_zero (Multiset.mem_singleton.mp e).symm

theorem wheel_size (z : ℂˣ) (m : ℕ) : (wheel z m).card = m := by
  induction m with
  | zero => simp [wheel]
  | succ m ih =>
      have e : wheel z (m+1) = wheel z m + {(z:ℂ)^m} := Finset.sum_range_succ _ _
      rw [e, Multiset.card_add,ih,Multiset.card_singleton]

theorem wheel_fixed (z : ℂˣ) (m : ℕ) (hm : z^m = 1) :
    sg z * tb (wheel z m) = tb (wheel z m) := by
  let f (k : ℕ) := tb ({(z:ℂ)^k} : Multiset ℂ)
  have he (k : ℕ) : sg z * f k = f (k+1) := by
    simp [f,sg_mul_tb_eq_tb_map,pow_succ']
  have h : (z:ℂ)^m = 1 := by simpa using congrArg (fun x : ℂˣ => (x : ℂ)) hm
  have hf : f m = f 0 := by simp [f,h]
  have e := Finset.sum_range_succ' f m
  rw [Finset.sum_range_succ,hf] at e
  rw [wheel,map_sum,Finset.mul_sum]
  change ∑ k ∈ Finset.range m, sg z * f k = ∑ k ∈ Finset.range m, f k
  simp_rw [he]
  exact (add_right_cancel e).symm

/-- The order bound is sharp with unrestricted competing sizes.
    Append one full orbit on either side while preserving both readings. -/
theorem wheel_switch (a c : Multiset ℂ) (z : ℂˣ) (m : ℕ)
    (pos : 0 < m) (hm : z^m = 1) :
    a + wheel z m ≠ a ∧
    tb (a + wheel z m) + tb c = tb a + tb (c + wheel z m) ∧
    sg z * tb (a + wheel z m) + tb c = sg z * tb a + tb (c + wheel z m) := by
  refine ⟨?_,?_,?_⟩
  · intro h
    have e := congrArg Multiset.card h
    rw [Multiset.card_add, wheel_size] at e
    omega
  · rw [map_add,map_add]
    ac_rfl
  · rw [map_add,map_add,mul_add,wheel_fixed z m hm]
    ac_rfl

end LVII.Twists
#print axioms LVII.Twists.wheel_switch

import Readings
import Moments

noncomputable section
open scoped Classical
open SolubleTowers.GroupRingCancellation
namespace LVII.Twists


/-- Only one distinguished character needs to be separate from the rest.
    Rival characters can be equal, and the distinguishing element can vary. -/
theorem distinguish {I G : Type} [Group G] (U : Subgroup G) (f : I → G →* ℂ)
    (i : I) (s : Finset I) (hi : i ∉ s) (c : I → ℂ)
    (sep : ∀ j ∈ s, ∃ t ∈ U, f i t ≠ f j t)
    (h : ∀ t ∈ U, ∑ j ∈ insert i s, f j t * c j = 0) : c i = 0 := by
  induction s using Finset.induction_on generalizing c with
  | empty => simpa using h 1 U.one_mem
  | insert j s hj ih =>
    obtain ⟨b,hb,hb'⟩ := sep j (Finset.mem_insert_self _ _)
    have hij : i ≠ j := fun e => hi (Finset.mem_insert.mpr (.inl e))
    have him : i ∉ s := fun e => hi (Finset.mem_insert_of_mem e)
    have h' (t) (ht : t ∈ U) :
        ∑ k ∈ insert i s, f k t * ((f k b - f j b) * c k) = 0 := by
      have hsum : ∑ k ∈ insert i (insert j s), f k t * ((f k b - f j b) * c k) = 0 := by
        calc
          _ = (∑ k ∈ insert i (insert j s), f k (b*t) * c k) -
              f j b * (∑ k ∈ insert i (insert j s), f k t * c k) := by
            rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
            refine Finset.sum_congr rfl fun k _ => ?_
            rw [map_mul]
            ring
          _ = 0 := by rw [h _ (U.mul_mem hb ht),h t ht,mul_zero,sub_zero]
      rw [Finset.insert_comm,Finset.sum_insert (by simp [hj,Ne.symm hij])] at hsum
      simpa only [sub_self,zero_mul,mul_zero,zero_add] using hsum
    have e := ih him (fun k => (f k b - f j b) * c k)
      (fun k hk => sep k (Finset.mem_insert_of_mem hk)) h'
    exact (mul_eq_zero.mp e).resolve_left (sub_ne_zero.mpr hb')

theorem powers_card (a b : Multiset ℂ) (ha : 0 ∉ a)
    (h : ∀ k : ℕ, 0 < k → k ≤ a.card → p a k = p b k) : a.card ≤ b.card := by
  by_contra! hlt
  let c := Multiset.replicate (a.card - b.card) (0 : ℂ)
  have e : a = b + c := by
    refine determined a (b+c) (by simp [c]; omega) ?_
    intro k hk hkn
    rw [h k hk hkn]
    simp [p,c,zero_pow hk.ne']
  have hz : (0 : ℂ) ∈ c := Multiset.mem_replicate.mpr ⟨by omega,rfl⟩
  exact ha (e.symm ▸ (Multiset.mem_add.mpr (Or.inr hz) : (0:ℂ) ∈ b+c))

theorem p_zero (a : Multiset ℂ) : p a 0 = (a.card : ℂ) := by
  induction a using Multiset.induction_on with
  | empty => simp [p]
  | cons x a ih => simp [p,add_comm]

/-- Equality of every assembly of positive multisets determines the prescribed
    nonzero observations if the k-th powers separate at each needed degree.
    The second system need not be given the labelled sizes in advance. -/
theorem recover {I G : Type} [Fintype I] [Group G]
    (U : Subgroup G) (g : I → G →* ℂˣ) (a b : I → Multiset ℂ)
    (hn : ∀ i, 0 ∉ a i)
    (sep : ∀ i j, j ≠ i → ∀ k : ℕ, 0 < k → k ≤ (a i).card →
      ∃ t ∈ U, (g i t : ℂ)^k ≠ (g j t : ℂ)^k)
    (h : ∀ t ∈ U, ∑ i, sg (g i t) * tb (a i) = ∑ i, sg (g i t) * tb (b i)) :
    a = b := by
  have eq (k : ℕ) (t : G) (ht : t ∈ U) :
      ∑ i, (g i t : ℂ) ^ k * p (a i) k = ∑ i, (g i t : ℂ) ^ k * p (b i) k := by
    simpa only [map_sum,map_mul,moment_sg,moment_tb] using congrArg (moment k) (h t ht)
  have he (i : I) (k : ℕ) (hk : 0 < k) (hkn : k ≤ (a i).card) : p (a i) k = p (b i) k := by
    let f : I → G →* ℂ := fun j => {
      toFun := fun t => (g j t : ℂ) ^ k
      map_one' := by simp
      map_mul' := by intro x y; simp [mul_pow] }
    refine sub_eq_zero.mp (distinguish U f i (Finset.univ.erase i)
      (Finset.notMem_erase i _) (fun j => p (a j) k - p (b j) k) ?_ ?_)
    · exact fun j hj => sep i j (Finset.ne_of_mem_erase hj) k hk hkn
    intro t ht
    rw [Finset.insert_erase (Finset.mem_univ _)]
    simp only [f, MonoidHom.coe_mk, OneHom.coe_mk, mul_sub, Finset.sum_sub_distrib]
    exact sub_eq_zero.mpr (eq k t ht)
  have hcard : ∑ i, (a i).card = ∑ i, (b i).card := by
    have hsum : ∑ i, ((a i).card : ℂ) = ∑ i, ((b i).card : ℂ) := by
      simpa [p_zero] using eq 0 1 U.one_mem
    exact_mod_cast hsum
  have le (i : I) := powers_card (a i) (b i) (hn i) (he i)
  funext i
  refine determined (a i) (b i) (le_antisymm (le i) ?_) (he i)
  by_contra! hlt
  exact (ne_of_lt (Finset.sum_lt_sum (fun j _ => le j) ⟨i,Finset.mem_univ _,hlt⟩)) hcard

end LVII.Twists

namespace SolubleTowers.GroupRingCancellation.Readings

variable {Ψ Ψ' 𝒞 W I : Type} [CommGroup Ψ] [CommGroup Ψ'] [MulAction Ψ 𝒞] [Fintype I]
  (d : Readings Ψ Ψ' 𝒞 W I)

def LocalPowers : Prop :=
  ∀ i j, j ≠ i → ∀ w k, 0 < k → k ≤ (d.Y i w).card →
    ∃ t ∈ d.U w, (d.val w (d.lam i t) : ℂ)^k ≠ (d.val w (d.lam j t) : ℂ)^k

theorem sufficient_order
    (ho : ∀ i j, j ≠ i → ∀ w, ∃ t ∈ d.U w,
      (d.Y i w).card < orderOf (d.val w (d.lam j t / d.lam i t))) :
    d.LocalPowers := by
  intro i j hji w k hk hkn
  obtain ⟨t,ht,hr⟩ := ho i j hji w
  refine ⟨t,ht,fun h => ?_⟩
  apply pow_ne_one_of_lt_orderOf hk.ne' (hkn.trans_lt hr)
  rw [map_div,div_pow,div_eq_one]
  exact Units.ext (by simpa using h.symm)
end SolubleTowers.GroupRingCancellation.Readings

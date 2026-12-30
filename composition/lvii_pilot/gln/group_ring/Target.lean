import Three
import Split

noncomputable section
open scoped Classical
open SolubleTowers.GroupRingCancellation
namespace SolubleTowers.GroupRingCancellation.Readings

variable {Ψ Ψ' 𝒞 W I : Type} [CommGroup Ψ] [CommGroup Ψ'] [MulAction Ψ 𝒞] [Fintype I]
  (d : Readings Ψ Ψ' 𝒞 W I)

/-- One diagonal character at each place. -/
def DiagonalMark (i : I) : Prop :=
  ∀ w, ∃ t ∈ d.U w, ∃ z : ℂˣ,
    2 * (∑ j, (d.Y j w).card) < orderOf z ∧ d.val w (d.lam i t) = z^2 ∧
    ∀ j, j ≠ i → d.val w (d.lam j t) = 1 ∨ d.val w (d.lam j t) = z

theorem one_list (i : I) (diag : d.DiagonalMark i)
    (M : I → Multiset 𝒞) (hs : ∀ i w, d.sph w (tz (M i)))
    (ha : ∀ a, d.packet Finset.univ (fun i => tz (M i)) a = tz (d.S a))
    (w : W) : d.Y i w = (M i).bind (d.ev w) := by
  obtain ⟨t,ht,z,ho,main,others⟩ := diag w
  refine LVII.Twists.three_total (fun j => d.val w (d.lam j t))
    (fun j => d.Y j w) (fun j => (M j).bind (d.ev w)) i z main others (d.h6 i w) ?_ ho ?_
  · intro hm
    obtain ⟨x,hx,h⟩ := Multiset.mem_bind.mp hm
    exact d.h5 w x (d.spherical_ofMultiset_iff.mp (hs i w) x hx) h
  intro l _
  have hu := (d.U w).pow_mem ht l
  have hw (j : I) : sg (d.val w (d.lam j t) : ℂ) ^ l = d.sv w (d.lam j (t^l)) := by
    rw [map_pow, map_pow]
    rfl
  simp only [hw]
  rw [← d.e_S hu, ← ha, packet,map_sum]
  exact Finset.sum_congr rfl fun j _ => by
    rw [d.e_act (d.h1 w (t^l) j hu) (hs j w),d.eval_ofMultiset]

/-- The diagonal conclusion needed after choosing one conjugate in step1. -/
theorem target (fresh : d.PairwiseFresh) (i : I) (diag : d.DiagonalMark i) :
    ∃ B : I → Multiset 𝒞, d.S 1 = ∑ j, B j ∧
      ∀ w, (∀ x ∈ B i, d.Sp w x) ∧ (B i).bind (d.ev w) = d.Y i w := by
  obtain ⟨X,h,hs,hp⟩ := d.assembly fresh
  choose B hB using fun j => exists_tz_eq_of_nonneg (X j) (hp j)
  have he (N : I → Multiset 𝒞) (a : Ψ') :
      d.packet Finset.univ (fun j => tz (N j)) a = tz (∑ j, (N j).map (d.lam j a • ·)) := by
    rw [packet,map_sum]
    exact Finset.sum_congr rfl fun j _ => act_multisetToFinsuppInt _ _
  have hx : (fun j => tz (B j)) = X := funext hB
  have hh (a) : d.packet Finset.univ (fun j => tz (B j)) a = tz (d.S a) := by
    rw [hx,h]
  have hsp (j w) : d.sph w (tz (B j)) := by rw [hB]; exact hs j w
  refine ⟨B,?_,fun w => ⟨d.spherical_ofMultiset_iff.mp (hsp i w),
    (d.one_list i diag B hsp hh w).symm⟩⟩
  have hm := multisetToFinsuppInt_inj ((hh 1).symm.trans (he B 1))
  simpa using hm

end SolubleTowers.GroupRingCancellation.Readings

#print axioms SolubleTowers.GroupRingCancellation.Readings.target

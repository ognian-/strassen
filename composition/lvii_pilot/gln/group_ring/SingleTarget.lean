import MarkOne

noncomputable section
open scoped Classical
open SolubleTowers.GroupRingCancellation
namespace SolubleTowers.GroupRingCancellation.Readings

variable {Ψ Ψ' 𝒞 W I : Type} [CommGroup Ψ] [CommGroup Ψ'] [MulAction Ψ 𝒞] [Fintype I]
  (d : Readings Ψ Ψ' 𝒞 W I)

/-- At each place one label is distinguished. No other local orders are needed. -/
def SingleMark (i : I) : Prop :=
  ∀ w, ∃ t ∈ d.U w,
    max (d.Y i w).card (LVII.Twists.others (fun j => d.Y j w) i).card <
      orderOf (d.val w (d.lam i t)) ∧
    ∀ j, j ≠ i → d.val w (d.lam j t) = 1

theorem single_list (i : I) (diag : d.SingleMark i)
    (M : I → Multiset 𝒞) (hs : ∀ i w, d.sph w (tz (M i)))
    (ha : ∀ a, d.packet Finset.univ (fun i => tz (M i)) a = tz (d.S a))
    (w : W) : d.Y i w = (M i).bind (d.ev w) := by
  obtain ⟨t,ht,ho,off⟩ := diag w
  have he (u) (hu : u ∈ d.U w) :
      ∑ j, d.sv w (d.lam j u) * tb (d.Y j w) =
        ∑ j, d.sv w (d.lam j u) * tb ((M j).bind (d.ev w)) := by
    rw [← d.e_S hu, ← ha, packet,map_sum]
    exact Finset.sum_congr rfl fun j _ => by
      rw [d.e_act (d.h1 w u j hu) (hs j w),d.eval_ofMultiset]
  refine LVII.Twists.two_total (fun j => d.val w (d.lam j t))
    (fun j => d.Y j w) (fun j => (M j).bind (d.ev w)) i off
    (fun j => d.h6 j w) ho ?_ (he _ ht)
  simpa using he 1 (d.U w).one_mem

/-- Single selected summand, with a decomposition valid at all places. -/
theorem single_target (fresh : d.PairwiseFresh) (i : I) (diag : d.SingleMark i) :
    ∃ B : I → Multiset 𝒞, d.S 1 = ∑ j, B j ∧
      ∀ w, (∀ x ∈ B i, d.Sp w x) ∧ (B i).bind (d.ev w) = d.Y i w := by
  obtain ⟨X,h,hs,hp⟩ := d.assembly fresh
  choose B hB using fun j => exists_tz_eq_of_nonneg (X j) (hp j)
  have he (N : I → Multiset 𝒞) (a : Ψ') :
      d.packet Finset.univ (fun i => tz (N i)) a = tz (∑ j, (N j).map (d.lam j a • ·)) := by
    rw [packet,map_sum]
    exact Finset.sum_congr rfl fun j _ => act_multisetToFinsuppInt _ _
  have hx : (fun j => tz (B j)) = X := funext hB
  have hh (a) : d.packet Finset.univ (fun j => tz (B j)) a = tz (d.S a) := by
    rw [hx,h]
  have hsp (j w) : d.sph w (tz (B j)) := by rw [hB]; exact hs j w
  refine ⟨B,?_,fun w => ⟨d.spherical_ofMultiset_iff.mp (hsp i w),
    (d.single_list i diag B hsp hh w).symm⟩⟩
  have hm := multisetToFinsuppInt_inj ((hh 1).symm.trans (he B 1))
  simpa using hm

end SolubleTowers.GroupRingCancellation.Readings

#print axioms SolubleTowers.GroupRingCancellation.Readings.single_target

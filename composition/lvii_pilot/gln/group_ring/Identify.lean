import OriginalClaim
import LocalOrder
import Split

noncomputable section
open scoped Classical
open Filter
open SolubleTowers.GroupRingCancellation
namespace SolubleTowers.GroupRingCancellation.Readings

variable {Ψ Ψ' 𝒞 W I : Type} [CommGroup Ψ] [CommGroup Ψ'] [MulAction Ψ 𝒞] [Fintype I]
  (d : Readings Ψ Ψ' 𝒞 W I)

/-- Local comparison uses a different twist for each rival, degree and place
    if necessary. There is no auxiliary place in this hypothesis. -/
theorem local_lists (localTests : d.LocalPowers)
    (M : I → Multiset 𝒞) (hs : ∀ i w, d.sph w (tz (M i)))
    (ha : ∀ a, d.packet Finset.univ (fun i => tz (M i)) a = tz (d.S a))
    (w : W) :
    (fun i => d.Y i w) = fun i => (M i).bind (d.ev w) := by
  apply LVII.Twists.recover (d.U w) (fun i => (d.val w).comp (d.lam i))
    _ _ (fun i => d.h6 i w) (fun i j he => localTests i j he w)
  intro t ht
  change (∑ i, d.sv w (d.lam i t) * tb (d.Y i w)) =
    ∑ i, d.sv w (d.lam i t) * tb ((M i).bind (d.ev w))
  rw [← d.e_S ht, ← ha, packet,map_sum]
  exact Finset.sum_congr rfl fun i _ => by
    rw [d.e_act (d.h1 w t i ht) (hs i w),d.eval_ofMultiset]

/-- Joint conclusion with the stronger all-twist reconstruction and uniqueness. -/
theorem full (fresh : d.PairwiseFresh) (localTests : d.LocalPowers) :
    ∃! M : I → Multiset 𝒞,
    (∀ a, d.S a = ∑ i, (M i).map (d.lam i a • ·)) ∧
    ∀ i w, (∀ x ∈ M i, d.Sp w x) ∧ (M i).bind (d.ev w) = d.Y i w := by
  obtain ⟨X,h,hs,hp⟩ := d.assembly fresh
  choose M hM using fun i => exists_tz_eq_of_nonneg (X i) (hp i)
  have he (N : I → Multiset 𝒞) (a : Ψ') :
      d.packet Finset.univ (fun i => tz (N i)) a =
      tz (∑ i, (N i).map (d.lam i a • ·)) := by
    rw [packet,map_sum]
    exact Finset.sum_congr rfl fun i _ => act_multisetToFinsuppInt _ _
  have hx : (fun i => tz (M i)) = X := funext hM
  have hh (a) : d.packet Finset.univ (fun i => tz (M i)) a = tz (d.S a) := by
    rw [hx,h]
  have hsp (i w) : d.sph w (tz (M i)) := by rw [hM]; exact hs i w
  refine ⟨M,⟨fun a => multisetToFinsuppInt_inj ((hh a).symm.trans (he M a)),
    fun i w => ⟨d.spherical_ofMultiset_iff.mp (hsp i w),
      (congrFun (d.local_lists localTests M hsp hh w) i).symm⟩⟩,?_⟩
  intro N hN
  funext i
  apply multisetToFinsuppInt_inj
  refine d.unique fresh ∅ Finset.univ (X := fun i => tz (N i))
    (Y := fun i => tz (M i)) ?_ i (Finset.mem_univ _)
  intro a _
  rw [he N,hh, hN.1]

end SolubleTowers.GroupRingCancellation.Readings

namespace LVII.Twists

/-- The original public interface, with the original right-hand side and binders.
    Only singleton instances of the ninth hypothesis are used. -/
theorem alternative : SolubleTowers.AlgebraicTwistSeparation := by
  intro Ψ Ψ' 𝒞 W I _ _ _ _ lam Un U val Sp ev Y S h1 h2 h3 h4 h5 h6 h7 h8 h9 h10
  let d : Readings Ψ Ψ' 𝒞 W I := ⟨lam,Un,U,val,Sp,ev,Y,S,h1,h2,h3,h4,h5,h6,h7,h8⟩
  have fresh : d.PairwiseFresh := by
    intro i j hji T
    obtain ⟨w, hw, t, ht, h⟩ := h9 i T
    have e := h {j} (Finset.singleton_nonempty _) (by simpa using hji.symm)
    rw [Finset.prod_singleton] at e
    exact ⟨w,hw,t,ht,e⟩
  have loc : d.LocalPowers := by
    apply d.sufficient_order
    intro i j hji w
    obtain ⟨t,ht,ht'⟩ := h10 i w w (Y i w).card
    exact ⟨t,(Subgroup.mem_inf.mp ht).1,ht' j hji⟩
  obtain ⟨M,⟨hm,hM⟩,_⟩ := d.full fresh loc
  refine ⟨M,?_,hM⟩
  simpa [d] using hm 1

end LVII.Twists

#print axioms SolubleTowers.GroupRingCancellation.Readings.assembly
#print axioms SolubleTowers.GroupRingCancellation.Readings.full
#print axioms LVII.Twists.alternative

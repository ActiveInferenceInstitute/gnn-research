import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import FepSketches.finite_probability

/-! An audit gate observes a validated join status. Its inputs omit the
production process that would distinguish an independent expectation from a
shared one. This module models the gate projection, not hash security. -/
namespace GnnResearchDomain

open FEP

structure AuditCase where
  allRowsVerified : Bool
  independentExpectation : Bool

def control : AuditCase := ⟨true, true⟩
def sharedValue : AuditCase := ⟨true, false⟩

/-- The two distinct production stories have identical status channels. -/
theorem status_channel_equal (X : Type) [Fintype X] :
    FiniteKernel.deterministic (fun _ : X => control.allRowsVerified) =
      FiniteKernel.deterministic (fun _ : X => sharedValue.allRowsVerified) := rfl

/-- Every finite prior over either completion channel gives the same law. -/
theorem status_law_equal {X : Type} [Fintype X] (prior : FiniteLaw X) :
    (FiniteKernel.deterministic (fun _ : X => control.allRowsVerified)).predictive prior =
      (FiniteKernel.deterministic (fun _ : X => sharedValue.allRowsVerified)).predictive prior :=
  congrArg (fun channel : FiniteKernel X Bool => channel.predictive prior)
    (status_channel_equal X)

/-- No decision function of the bit can identify the two production processes. -/
theorem gate_does_not_identify_independence :
    ¬ ∃ decide : Bool → Bool,
      decide control.allRowsVerified = control.independentExpectation ∧
      decide sharedValue.allRowsVerified = sharedValue.independentExpectation := by
  rintro ⟨decide, good, shared⟩
  change decide true = true at good
  change decide true = false at shared
  rw [good] at shared
  cases shared

#print axioms status_channel_equal
#print axioms status_law_equal
#print axioms gate_does_not_identify_independence

/-- Only declared ancestors other than the permitted protocol are disqualifying. -/
def DisjointBeyond {α : Type} (permitted left right : Set α) : Prop :=
  ∀ x, x ∈ left → x ∈ right → x ∈ permitted

/-- A rejection witness survives any expansion of the ancestry graph. -/
theorem rejection_monotone {α : Type} {protocol left right left' right' : Set α}
    (hl : left ⊆ left') (hr : right ⊆ right')
    (bad : ¬ DisjointBeyond protocol left right) :
    ¬ DisjointBeyond protocol left' right' := by
  intro good
  exact bad (fun x hx hy => good x (hl hx) (hr hy))

/-- The error on a visible record shared by two hidden histories is bounded below
by the smaller mass, including for randomized acceptance. -/
theorem collision_lower_bound (clean hidden accept : ℝ)
    (lo : 0 ≤ accept) (hi : accept ≤ 1) :
    min clean hidden ≤ clean * (1 - accept) + hidden * accept := by
  have a := mul_le_mul_of_nonneg_right (min_le_left clean hidden) (sub_nonneg.mpr hi)
  have b := mul_le_mul_of_nonneg_right (min_le_right clean hidden) lo
  linarith

#print axioms rejection_monotone
#print axioms collision_lower_bound

end GnnResearchDomain

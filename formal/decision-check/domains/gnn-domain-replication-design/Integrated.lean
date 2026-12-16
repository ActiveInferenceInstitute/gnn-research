import DecisionBridge

namespace Integrated.Replication
open FEP FEP.JointRiskMargins
noncomputable section

/-- Fix the source and all non-audit fees before choosing whether to deploy. -/
def deploymentLoss {X : Type*} (effect : X → ℝ) (cut : ℝ) (x : X) (u : Bool) : ℝ :=
  if u then cut - effect x else 0

theorem primary_audit {X Y : Type*} [Fintype X] [Fintype Y]
    (effect : X → ℝ) (cut fee base : ℝ) (p : FiniteLaw X) (K : FiniteKernel X Y) :
    let l := deploymentLoss effect cut;
    -(observedRisk l p K) - (base + fee) > -(blindRisk l p) - base ↔
      fee < ∑ y, max 0 (gap l p K y) ∧ fee < ∑ y, max 0 (-gap l p K y) := by
  dsimp only
  rw [← worth_price_iff]
  constructor <;> intro <;> linarith

theorem primary_fixed_action {X Y : Type*} [Fintype X] [Fintype Y]
    (effect : X → ℝ) (cut fee : ℝ) (p : FiniteLaw X) (K : FiniteKernel X Y)
    (hf : 0 < fee) (h : ∀ y v, jointRisk (deploymentLoss effect cut) p K y true ≤
      jointRisk (deploymentLoss effect cut) p K y v) :
    blindRisk (deploymentLoss effect cut) p <
      observedRisk (deploymentLoss effect cut) p K + fee :=
  no_paid_switch _ _ _ true h fee hf

/-- The third observable symbol combines both unreported signs. -/
def missing (yes pos neg : ℝ) : ℝ := yes*(1-pos) + (1-yes)*(1-neg)

theorem second_omission (yesPlus yesMinus pos neg : ℝ) :
    missing yesMinus pos neg - missing yesPlus pos neg =
      (yesPlus - yesMinus)*(pos-neg) := by unfold missing; ring

theorem second_evidence (yesPlus yesMinus pos neg : ℝ) (hs : yesMinus < yesPlus) :
    missing yesPlus pos neg < missing yesMinus pos neg ↔ neg < pos := by
  rw [← sub_pos, second_omission, mul_pos_iff_of_pos_left (sub_pos.mpr hs), sub_pos]

theorem second_ignorable (a b r : ℝ) : missing a r r = missing b r r := by
  unfold missing
  ring

end
end Integrated.Replication

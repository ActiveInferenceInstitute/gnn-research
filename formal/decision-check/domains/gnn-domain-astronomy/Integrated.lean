import DecisionBridge

namespace Integrated.Astronomy
open FEP FEP.DecisionRisk FEP.JointRiskMargins
noncomputable section

def wrong (truth label : Bool) : ℝ := if truth = label then 0 else 1

/-- For balanced classes and a symmetric reading, the optimal binary label has risk 1-a. -/
theorem primary_terminal (a cost abstain : ℝ) (ha : a ∈ Set.Icc (1 / 2 : ℝ) 1) :
    observedRisk wrong boolFairLaw (BinaryObservation.sensor a ha) + cost < abstain ↔
      1-a+cost < abstain := by
  have g : BinaryObservation.Gaps wrong 0 (-1) := by norm_num [BinaryObservation.Gaps, wrong]
  have h := symmetric_value_eq wrong ha
  rw [BinaryObservation.value_eq ha g, abs_zero, abs_neg, abs_one, mul_one, sub_zero,
    max_eq_right (by linarith [ha.1] : 0 ≤ 2*a-1), value] at h
  have blind : blindRisk wrong boolFairLaw = 1 / 2 := by
    norm_num [blindRisk, boolFairLaw, wrong]
  rw [blind] at h
  constructor <;> intro <;> linarith

theorem primary_break_even : (1:ℝ)-157/200+7/200 = 1/4 := by norm_num

theorem second_population (a b prevalence : ℝ) (h : a < b) :
    (b-prevalence)^2 < (a-prevalence)^2 ↔ a+b < 2*prevalence := by
  rw [← sub_pos, show (a-prevalence)^2 - (b-prevalence)^2 =
    (b-a)*(2*prevalence-(a+b)) by ring, mul_pos_iff_of_pos_left (sub_pos.mpr h), sub_pos]

theorem second_field (a b field : ℝ) (h : a < b) :
    |b-field| < |a-field| ↔ a+b < 2*field := absolute_switch a b field h

theorem second_reversal :
    ((3/10:ℝ)-22/100)^2 > (2/10-22/100)^2 ∧ |(3/10:ℝ)-3/10| < |2/10-3/10| := by
  norm_num

end
end Integrated.Astronomy

import JointRiskMargins

/-!
Shared reductions for terminal decisions. A loss table describes two available
actions. Its joint margins include report masses, even for impossible reports.
No statement identifies an empirical generator with a particular finite law.
-/

namespace Integrated
open FEP FEP.DecisionRisk FEP.JointRiskMargins
noncomputable section
variable {X Y : Type*} [Fintype X] [Fintype Y]

/-- An action that weakly dominates after every report also defeats any paid reader. -/
theorem no_paid_switch (loss : X → Bool → ℝ) (p : FiniteLaw X) (K : FiniteKernel X Y)
    (u : Bool) (h : ∀ y v, jointRisk loss p K y u ≤ jointRisk loss p K y v)
    (fee : ℝ) (paid : 0 < fee) :
    blindRisk loss p < observedRisk loss p K + fee := by
  have hz := (value_zero_iff loss p K).mpr ⟨u, h⟩
  unfold value at hz
  linarith

/-- A second observation can only help if the new optimized loss plus its fee is lower. -/
theorem fair_fee (loss : Bool → Bool → ℝ) {a b d fee : ℝ}
    (ha : a ∈ Set.Icc (1 / 2 : ℝ) 1) (hg : BinaryObservation.Gaps loss b d) (hf : 0 ≤ fee) :
    fee < value loss boolFairLaw (BinaryObservation.sensor a ha) ↔
      |b| + 2 * fee < (2 * a - 1) * |d| := by
  rw [symmetric_value_eq, BinaryObservation.value, lt_sub_iff_add_lt, add_comm]
  exact BinaryObservation.worth_price_iff ha hg hf

/-- Adjacent absolute-error actions exchange rank exactly at their midpoint. -/
theorem absolute_switch (a b t : ℝ) (hab : a < b) :
    |b - t| < |a - t| ↔ a + b < 2*t := by
  rcases le_total b t with h | h
  · rw [abs_of_nonpos (by linarith : b-t ≤ 0), abs_of_nonpos (by linarith : a-t ≤ 0)]
    constructor <;> intro <;> linarith
  rcases le_total t a with k | k
  · rw [abs_of_nonneg (by linarith : 0 ≤ b-t), abs_of_nonneg (by linarith : 0 ≤ a-t)]
    constructor <;> intro <;> linarith
  rw [abs_of_nonneg (by linarith : 0 ≤ b-t), abs_of_nonpos (by linarith : a-t ≤ 0)]
  constructor <;> intro <;> linarith

/-- Delivering an increment succeeds only if its realized gain exceeds the charge. -/
theorem net_benefit (old new base extra : ℝ) :
    new - (base + extra) > old - base ↔ new - old > extra := by
  constructor <;> intro <;> linarith

end
end Integrated

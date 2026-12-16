import DecisionBridge

namespace Integrated.Supply
open FEP FEP.DecisionRisk FEP.JointRiskMargins
noncomputable section

/-- Orders 4 and 14. Excess costs 2 per unit and shortfall costs 3. -/
def terminalCost (high big : Bool) : ℝ :=
  if high then (if big then 0 else 10*3) else (if big then 10*2 else 0)

theorem primary_report (a : ℝ) (ha : a ∈ Set.Icc (1 / 2 : ℝ) 1) :
    1 < value terminalCost boolFairLaw (BinaryObservation.sensor a ha) ↔
      16/25 < a := by
  have g : BinaryObservation.Gaps terminalCost (-5) (-25) := by
    norm_num [BinaryObservation.Gaps, terminalCost]
  rw [fair_fee _ ha g (by norm_num)]
  norm_num
  constructor <;> intro <;> linarith

theorem primary_exact_fee :
    value terminalCost boolFairLaw (BinaryObservation.sensor (16/25) (by constructor <;> norm_num)) = 1 := by
  have g : BinaryObservation.Gaps terminalCost (-5) (-25) := by
    norm_num [BinaryObservation.Gaps, terminalCost]
  rw [symmetric_value_eq, BinaryObservation.value_eq _ g]
  norm_num

/-- Difference convention is new minus old. A positive saved count means fewer losses. -/
theorem second_balance (purchaseDelta saved wasteDelta heldDelta orderCost carry shortage wasteCost : ℝ)
    (balance : purchaseDelta = saved + wasteDelta) :
    orderCost*purchaseDelta + carry*heldDelta - shortage*saved + wasteCost*wasteDelta < 0 ↔
      carry*heldDelta + (orderCost+wasteCost)*wasteDelta < (shortage-orderCost)*saved := by
  subst purchaseDelta
  constructor <;> intro <;> linarith

theorem second_extra_waste :
    (6/10:ℝ)*(1+2) - 4*1 + 2*2 > 0 := by norm_num

end
end Integrated.Supply

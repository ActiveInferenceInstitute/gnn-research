import DecisionBridge

namespace Integrated.Archive
noncomputable section

/-- All reads are eligible, unique and budgeted. The second set extends the first. -/
def retrieval (hits reads reward : ℝ) : ℝ := hits*(reward-1) - (reads-hits)

theorem primary_add (hits reads extraHits extraReads reward : ℝ) :
    retrieval (hits+extraHits) (reads+extraReads) reward > retrieval hits reads reward ↔
      reward * extraHits > extraReads := by
  unfold retrieval
  constructor <;> intro <;> linarith

theorem primary_recall_tie :
    retrieval 1 3 3 = retrieval 0 0 3 ∧ (1:ℕ)-1 < 1-0 := by norm_num [retrieval]

/-- The predecessor and successor are both visible and there is only one edge. -/
def target (effective cutoff : ℕ) : Bool := decide (effective < cutoff)
def observed (effective released cutoff : ℕ) : Bool :=
  decide (effective < cutoff ∧ released < cutoff)
def cost (chosen truth : Bool) (penalty : ℝ) : ℝ := if chosen = truth then 0 else penalty

theorem second_latest (effective cutoff : ℕ) (penalty : ℝ) (h : 0 < penalty) :
    cost true (target effective cutoff) penalty = penalty ↔ cutoff ≤ effective := by
  by_cases he : effective < cutoff
  · simp [cost, target, he, not_le.mpr he, ne_of_lt h]
  simp [cost, target, he, le_of_not_gt he]

theorem second_withheld (effective released cutoff : ℕ) (he : effective < cutoff)
    (hr : cutoff ≤ released) (penalty : ℝ) (hp : 0 < penalty) :
    cost true (target effective cutoff) penalty <
      cost (observed effective released cutoff) (target effective cutoff) penalty := by
  simp [cost, target, observed, he, not_lt.mpr hr, hp]

end
end Integrated.Archive

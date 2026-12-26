import Std

-- A repair is adequate for the chosen observations when the traces agree.
-- Cost counts target implementations changed, not differing state samples.
def cost {α : Type} [DecidableEq α] (x y : α) : Nat := if x = y then 0 else 1

theorem minimum {α : Type} [DecidableEq α] (x y : α) :
    (∀ z, cost x y ≤ cost x z + cost y z) ∧
    (∃ z, cost x y = cost x z + cost y z) := by
  constructor
  · intro z
    by_cases e : x = z
    · subst z
      simp [cost, eq_comm]
    · simp [cost, e]
      split <;> omega
  · exact ⟨y, by simp [cost]⟩

-- Two observations agreeing alone cannot certify an unobserved third.
theorem third_unknown (x : Bool) :
    (∃ z, x = z) ∧ (∃ z, x ≠ z) := by
  exact ⟨⟨x,rfl⟩, ⟨!x, by cases x <;> decide⟩⟩
#print axioms minimum
#print axioms third_unknown

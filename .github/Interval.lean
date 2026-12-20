import Std

-- x = p / q, q positive. No assumptions about the generator or ROS.
def holds (p q : Int) : Prop := 2 * (if p < 0 then -p else p) ≤ 5 * q

theorem closed_interval (p q : Int) (hq : 0 < q) :
    holds p q ↔ -5 * q ≤ 2 * p ∧ 2 * p ≤ 5 * q := by
  unfold holds
  split <;> omega

theorem outside (p q : Int) (hq : 0 < q) :
    ¬ holds p q ↔ 2 * p < -5 * q ∨ 5 * q < 2 * p := by
  rw [closed_interval p q hq]
  omega

-- No decision on X alone can decide membership in a radius-2.5 disk.
theorem x_insufficient :
    ¬ ∃ decideX : Int → Prop, ∀ x y : Int, decideX x ↔ 4 * (x*x + y*y) ≤ 25 := by
  rintro ⟨d, h⟩
  have atOrigin : d 0 := (h 0 0).mpr (by decide)
  exact (by decide : ¬ 4 * ((0:Int)*0 + 3*3) ≤ 25) ((h 0 3).mp atOrigin)

#print axioms closed_interval
#print axioms outside
#print axioms x_insufficient

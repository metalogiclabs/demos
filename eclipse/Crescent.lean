import Std

-- The external checker supplies the two integer products for each pair of disks.
-- The planet is larger in apparent radius and the shifted dot product is positive.
structure Sample where
  shiftedDot : Nat
  product : Nat
  stock : Bool
  fixed : Bool

def visible (s : Sample) : Bool := decide (s.shiftedDot ^ 2 < s.product)

def changes (f : Sample → Bool) (xs : List Sample) : Nat :=
  (xs.filter fun s => f s != s.stock).length

theorem minimal (xs : List Sample) (ok : xs.all (fun s => s.fixed == visible s) = true)
    (other : Sample → Bool) (correct : ∀ s ∈ xs, other s = visible s) :
    changes Sample.fixed xs ≤ changes other xs := by
  have same : ∀ s ∈ xs, s.fixed = other s := by
    intro s h
    rw [correct s h]
    exact eq_of_beq_eq_true (List.all_eq_true.mp ok s h)
  clear ok correct
  induction xs with
  | nil => exact Nat.le_refl _
  | cons a tail ih =>
    have h := same a (by simp)
    have rest := ih (fun s m => same s (List.mem_cons_of_mem _ m))
    unfold changes at *
    simp only [List.filter_cons, h]
    split <;> simp [rest]

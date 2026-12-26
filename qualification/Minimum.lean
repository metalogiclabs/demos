import Std

-- Magnitudes in common integer units, finite samples only.
def alarm (limit x : Nat) : Bool := decide (limit < x)

-- Exactly when every permitted magnitude in a closed interval agrees.
theorem interval (t lo hi : Nat) (h : lo ≤ hi) :
    (∀ x, lo ≤ x → x ≤ hi → alarm t x = alarm t lo) ↔
    hi ≤ t ∨ t < lo := by
  simp only [alarm, decide_eq_decide]
  constructor
  · intro all
    have e := all hi h (Nat.le_refl hi)
    omega
  · intro ok x l u
    omega

-- Every sufficient representation must separate opposite verdicts.
theorem minimum {α : Type} (t : Nat) (encode : Nat → α) :
    (∃ decode : α → Bool, ∀ x, decode (encode x) = alarm t x) ↔
    (∀ x y, encode x = encode y → alarm t x = alarm t y) := by
  constructor
  · rintro ⟨d, hd⟩ x y e
    rw [← hd x, ← hd y, e]
  · intro h
    classical
    refine ⟨fun a => decide (∃ x, encode x = a ∧ alarm t x = true), ?_⟩
    intro x
    cases hx : alarm t x with
    | true => exact decide_eq_true ⟨x, rfl, hx⟩
    | false =>
      apply decide_eq_false
      rintro ⟨y, e, hy⟩
      exact Bool.noConfusion (hy.symm.trans ((h y x e).trans hx))

theorem one_bit (t : Nat) :
    (∃ d : Bool → Bool, ∀ x, d (alarm t x) = alarm t x) ∧
    alarm t t ≠ alarm t (t+1) := by
  exact ⟨⟨id, fun _ => rfl⟩, by simp [alarm]⟩

-- Round a nonnegative integer to a grid with ties to even.
def rnd (n g : Nat) :=
  let q := n / g
  let r := n % g
  if 2*r < g ∨ (2*r = g ∧ q%2 = 0) then q*g else (q+1)*g

-- Unit 2^-105. Product lies in [1/2,1), sum in [2,4).
-- a = -(2^52+1)/2^53, b = -(2^52+1)/2^52, c = 2.
theorem witness :
    let p := (2^52+1)^2
    let c := 2^106
    let t := 5*2^104
    2^104 ≤ p ∧ p < 2^105 ∧
    2^106 ≤ p+c ∧ p+c < 2^107 ∧
    rnd (rnd p (2^52) + c) (2^54) = t ∧
    rnd (p+c) (2^54) = t + 2^54 := by decide
#print axioms interval
#print axioms minimum
#print axioms one_bit
#print axioms witness

-- With identical operands the extra observation can be omitted precisely
-- when both permitted evaluation paths yield the same decision.
def verdict (t split fused : Nat) (mode : Bool) :=
  alarm t (if mode then fused else split)

theorem need_mode {α : Type} (t split fused : Nat) (obs : Bool → α) :
    (∃ d : α → Bool, ∀ m, d (obs m) = verdict t split fused m) ↔
    alarm t split = alarm t fused ∨ obs false ≠ obs true := by
  constructor
  · rintro ⟨d, hd⟩
    by_cases h : obs false = obs true
    · left
      exact (hd false).symm.trans ((congrArg d h).trans (hd true))
    · exact Or.inr h
  · classical
    rintro (same | sep)
    · exact ⟨fun _ => alarm t split, by intro m; cases m; exact rfl; exact same⟩
    · refine ⟨fun a => if a = obs true then alarm t fused else alarm t split, ?_⟩
      intro m
      cases m <;> simp [verdict, sep]
#print axioms need_mode

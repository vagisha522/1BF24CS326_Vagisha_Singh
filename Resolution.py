import copy


# --- 1. Unification Helper Functions ---
def is_variable(term):
  return isinstance(term, str) and term[0].islower()


def occurs_check(var, x, theta):
  if var == x:
    return True
  elif is_variable(x) and x in theta:
    return occurs_check(var, theta[x], theta)
  elif isinstance(x, tuple):
    return any(occurs_check(var, arg, theta) for arg in x)
  return False


def unify(x, y, theta=None):
  if theta is None:
    theta = {}
  if theta is None:
    return None
  if x == y:
    return theta
  if is_variable(x):
    return unify_var(x, y, theta)
  if is_variable(y):
    return unify_var(y, x, theta)
  if isinstance(x, tuple) and isinstance(y, tuple) and len(x) == len(y):
    for a, b in zip(x, y):
      theta = unify(a, b, theta)
      if theta is None:
        return None
    return theta
  return None


def unify_var(var, x, theta):
  if var in theta:
    return unify(theta[var], x, theta)
  if is_variable(x) and x in theta:
    return unify(var, theta[x], theta)
  if occurs_check(var, x, theta):
    return None
  new_theta = theta.copy()
  new_theta[var] = x
  return new_theta


def substitute(clause, theta):
  new_clause = []
  for neg, pred, args in clause:
    new_args = []
    for arg in args:
      val = arg
      while is_variable(val) and val in theta:
        val = theta[val]
      new_args.append(val)
    new_clause.append((neg, pred, tuple(new_args)))
  # Remove duplicate literals in a clause
  return tuple(dict.fromkeys(new_clause))


# --- 2. Resolution Rule ---
def resolve(ci, cj):
  resolvents = []
  for i, (neg1, pred1, args1) in enumerate(ci):
    for j, (neg2, pred2, args2) in enumerate(cj):
      # Check for complementary literals (one negated, one positive, same predicate)
      if neg1 != neg2 and pred1 == pred2:
        theta = unify(args1, args2, {})
        if theta is not None:
          # Combine remaining literals and apply substitution
          rem_i = ci[:i] + ci[i + 1 :]
          rem_j = cj[:j] + cj[j + 1 :]
          new_clause = substitute(rem_i + rem_j, theta)
          resolvents.append((new_clause, theta))
  return resolvents


def format_clause(clause):
  if not clause:
    return "EMPTY CLAUSE (□) -> CONTRADICTION!"
  parts = []
  for neg, pred, args in clause:
    prefix = "~" if neg else ""
    parts.append(f"{prefix}{pred}({', '.join(args)})")
  return " | ".join(parts)


# --- 3. FOL Resolution Engine ---
def fol_resolution(kb, negated_goal):
  clauses = list(kb) + [negated_goal]
  step = 1

  print("--- INITIAL CLAUSES IN KB ---")
  for idx, c in enumerate(clauses, 1):
    print(f"{idx}. {format_clause(c)}")
  print("\n--- RESOLUTION STEPS ---")

  while True:
    new_clauses = []
    n = len(clauses)
    for i in range(n):
      for j in range(i + 1, n):
        resolvents = resolve(clauses[i], clauses[j])
        for res, theta in resolvents:
          if res not in clauses and res not in [c[0] for c in new_clauses]:
            print(f"Step {step}: Resolve [{i+1}] and [{j+1}]")
            if theta:
              print(f"   Substitution: {theta}")
            print(f"   Result: {format_clause(res)}\n")
            step += 1

            if len(res) == 0:
              print(
                  "✅ PROVED: Empty clause derived! Therefore, 'John likes"
                  " peanuts' is TRUE."
              )
              return True
            new_clauses.append((res, theta))

    if not new_clauses:
      print("❌ FAILED: Cannot derive empty clause.")
      return False

    for res, _ in new_clauses:
      clauses.append(res)


# --- 4. Knowledge Base Setup (Literal format: (is_negated, Predicate, (args...))) ---
if __name__ == "__main__":
  KB = [
      ((True, "Food", ("x",)), (False, "Likes", ("John", "x"))),  # 1
      ((False, "Food", ("Apple",)),),  # 2a
      ((False, "Food", ("Vegetables",)),),  # 2b
      (
          (True, "Eats", ("y", "z")),
          (False, "Killed", ("y",)),
          (False, "Food", ("z",)),
      ),  # 3
      ((False, "Eats", ("Anil", "Peanuts")),),  # 4a
      ((False, "Alive", ("Anil",)),),  # 4b
      ((True, "Eats", ("Anil", "w")), (False, "Eats", ("Harry", "w"))),  # 5
      ((True, "Alive", ("k",)), (True, "Killed", ("k",))),  # 6
      ((False, "Killed", ("m",)), (False, "Alive", ("m",))),  # 7
  ]

  NEGATED_GOAL = ((True, "Likes", ("John", "Peanuts")),)  # 8

  fol_resolution(KB, NEGATED_GOAL)
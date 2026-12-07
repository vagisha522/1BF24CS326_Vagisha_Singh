import math

# --- Game Tree Setup (from the second slide) ---
# Terminal nodes hold integer utility values.
# Internal nodes hold dictionaries mapping actions ('Left', 'Right') to child states.
GAME_TREE = {
    "Left": {  # MIN node
        "Left": {"Left": 10, "Right": 9},  # MAX node
        "Right": {"Left": 14, "Right": 18},  # MAX node (18 gets pruned)
    },
    "Right": {  # MIN node
        "Left": {"Left": 5, "Right": 4},  # MAX node
        "Right": {
            "Left": 50,
            "Right": 3,
        },  # MAX node (entire branch gets pruned)
    },
}


# --- Helper Functions (matching the pseudocode) ---
def terminal_test(state):
  return isinstance(state, (int, float))


def utility(state):
  return state


def actions(state):
  return list(state.keys())


def result(state, action):
  return state[action]


# --- Alpha-Beta Search Algorithm (from the first slide) ---
def alpha_beta_search(state):
  best_action = None
  v = -math.inf
  alpha = -math.inf
  beta = math.inf

  # Find the action in ACTIONS(state) that yields the highest MIN-VALUE
  for action in actions(state):
    val = min_value(result(state, action), alpha, beta)
    if val > v:
      v = val
      best_action = action
    alpha = max(alpha, v)

  return best_action, v


def max_value(state, alpha, beta):
  if terminal_test(state):
    return utility(state)

  v = -math.inf
  for a in actions(state):
    v = max(v, min_value(result(state, a), alpha, beta))
    if v >= beta:
      print(f"Pruned at MAX node (v={v} >= beta={beta})")
      return v
    alpha = max(alpha, v)
  return v


def min_value(state, alpha, beta):
  if terminal_test(state):
    return utility(state)

  v = math.inf
  for a in actions(state):
    v = min(v, max_value(result(state, a), alpha, beta))
    if v <= alpha:
      print(f"Pruned at MIN node (v={v} <= alpha={alpha})")
      return v
    beta = min(beta, v)
  return v


# --- Run the Algorithm ---
if __name__ == "__main__":
  chosen_action, optimal_value = alpha_beta_search(GAME_TREE)
  print(f"\nOptimal Action at Root: {chosen_action}")
  print(f"Optimal Value at Root: {optimal_value}")

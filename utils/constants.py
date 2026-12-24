"""Fixed values for the Game Theory Showcase.

This module holds data only: payoffs, action names, limits and defaults.
The game modules (games/*.py) read these values and pass them to the
engine (elements/), which never imports game-specific constants itself.

To experiment, change a number here and re-run the showcase. No logic
needs to change.
"""

# ════════════════════════════════════════════════════════════════════
# Simulation
# ════════════════════════════════════════════════════════════════════
DEFAULT_ROUNDS = 100
MIN_ROUNDS = 10
MAX_ROUNDS = 10_000

DEFAULT_SEED = 42  # fixed seed so every run prints the same averages
MIN_SEED = 0  # Python ignores the minus sign: seed -42 repeats seed 42
MAX_SEED = 999_999

# Tolerance for comparing floating-point payoffs (e.g. "is a > b?").
EPSILON = 1e-9


# ════════════════════════════════════════════════════════════════════
# Two-player matrix games
#
# Payoffs are stored as {(row_action, col_action): (p1_payoff, p2_payoff)}.
# Player 1 chooses the row, Player 2 chooses the column.
# ════════════════════════════════════════════════════════════════════

# ── Prisoner's Dilemma ──────────────────────────────────────────────
# Required order: Temptation 9 > Reward 6 > Punishment 1 > Sucker -2,
# and 2 × Reward > Temptation + Sucker (12 > 7).
# Defect is strictly dominant, yet (Defect, Defect) is worse for both
# than (Cooperate, Cooperate).
PD_NAME = "Prisoner's Dilemma"
PD_DESCRIPTION = (
    "Two prisoners are questioned separately. Each can cooperate with the "
    "other by staying silent, or defect by confessing. Payoffs are scores, "
    "not years in prison, so higher is better."
)
PD_PLAYERS = ("Prisoner 1", "Prisoner 2")
PD_ACTIONS = ("Cooperate", "Defect")
PD_PAYOFFS = {
    ("Cooperate", "Cooperate"): (6, 6),
    ("Cooperate", "Defect"):    (-2, 9),
    ("Defect",    "Cooperate"): (9, -2),
    ("Defect",    "Defect"):    (1, 1),
}

# ── Battle of the Sexes ─────────────────────────────────────────────
# Both want to go out together, but Player 1 prefers the Concert and
# Player 2 prefers Football. Mismatches are unequal: ending up at your
# own favourite alone (1) beats ending up alone at the other's (0).
# Two pure equilibria plus one mixed (5/7 and 2/7).
BOS_NAME = "Battle of the Sexes"
BOS_DESCRIPTION = (
    "Two partners want to spend the evening together, but each chooses "
    "where to go without asking the other. Player 1 prefers the Concert "
    "and Player 2 prefers Football."
)
BOS_PLAYERS = ("Player 1", "Player 2")
BOS_ACTIONS = ("Concert", "Football")
BOS_PAYOFFS = {
    ("Concert",  "Concert"):  (5, 3),
    ("Concert",  "Football"): (1, 1),
    ("Football", "Concert"):  (0, 0),
    ("Football", "Football"): (3, 5),
}

# ── Stag Hunt ───────────────────────────────────────────────────────
# Required order: Stag together 10 > Hare alone 7 > Hare together 5 >
# Stag alone 1. Hunting stag together pays most, but hare is the safer
# choice. Mixed equilibrium: Stag with probability 4/7.
STAG_NAME = "Stag Hunt"
STAG_DESCRIPTION = (
    "Two hunters each choose what to hunt without asking the other. A stag "
    "is worth the most, but it takes both of them to catch it. A hare is "
    "worth less, but each hunter can catch one alone."
)
STAG_PLAYERS = ("Hunter 1", "Hunter 2")
STAG_ACTIONS = ("Stag", "Hare")
STAG_PAYOFFS = {
    ("Stag", "Stag"): (10, 10),
    ("Stag", "Hare"): (1, 7),
    ("Hare", "Stag"): (7, 1),
    ("Hare", "Hare"): (5, 5),
}

# ── Matching Pennies ────────────────────────────────────────────────
# Zero-sum with uneven stakes: the Matcher wins 3 on Heads-Heads and
# 1 on Tails-Tails, and loses 2 on any mismatch. No pure equilibrium.
# Mixed equilibrium: both play Heads with probability 3/8, and the
# game's value is -1/8 for the Matcher (the Mismatcher has the edge).
MP_NAME = "Matching Pennies"
MP_DESCRIPTION = (
    "Two players show one side of a coin at the same time. The Matcher "
    "wins if the sides match, and the Mismatcher wins if they differ. "
    "Whatever one player wins, the other loses."
)
MP_PLAYERS = ("Matcher", "Mismatcher")
MP_ACTIONS = ("Heads", "Tails")
MP_PAYOFFS = {
    ("Heads", "Heads"): (3, -3),
    ("Heads", "Tails"): (-2, 2),
    ("Tails", "Heads"): (-2, 2),
    ("Tails", "Tails"): (1, -1),
}


# ════════════════════════════════════════════════════════════════════
# N-player games
# ════════════════════════════════════════════════════════════════════

# ── Tragedy of the Commons ──────────────────────────────────────────
# Each herder grazes Low (2 goats) or High (3 goats) on a shared pasture.
#   capacity = TOC_CAPACITY_PER_PLAYER × N + TOC_CAPACITY_BASE
#   payoff_i = goats_i × (capacity − total goats grazed)
# High is strictly dominant for every N from 2 to 12, yet everyone
# choosing Low pays more (N = 4: 18 each vs 15 each).
TOC_NAME = "Tragedy of the Commons"
TOC_DESCRIPTION = (
    "Several herders share one pasture, and each decides how many goats to "
    "graze there. Every extra goat helps its owner, but leaves less grass "
    "for everyone's goats."
)
TOC_PLAYER_LABEL = "Herder"
TOC_DEFAULT_PLAYERS = 4
TOC_MIN_PLAYERS = 2
TOC_MAX_PLAYERS = 12  # 2^12 = 4,096 profiles to check
TOC_ACTIONS = {"Low": 2, "High": 3}  # action name -> goats grazed
TOC_CAPACITY_PER_PLAYER = 4
TOC_CAPACITY_BASE = 1

# ── Voting ──────────────────────────────────────────────────────────
# A town votes on which project to build. Plurality vote: the project
# with the most votes wins. A tie is settled by a fair lottery among
# the tied projects, so a voter's payoff is their average utility over
# the tied projects.
VOTE_NAME = "Voting"
VOTE_DESCRIPTION = (
    "A town votes on which project to build, and the one with the most "
    "votes wins. Voters rank the projects differently, so a vote for a "
    "second choice can sometimes pay more than a vote for a favourite."
)
VOTE_PLAYER_LABEL = "Voter"
VOTE_DEFAULT_PLAYERS = 3
VOTE_MIN_PLAYERS = 2
VOTE_MAX_PLAYERS = 8  # 3^8 = 6,561 profiles to check
VOTE_CANDIDATES = ("Park", "Library", "Market")
# Utility for a voter's 1st, 2nd, 3rd choice. A 2nd choice (3) is
# almost as good as a 1st (4), so backing a compromise can pay off:
# with 3 voters, honest voting is NOT a Nash equilibrium.
VOTE_RANK_UTILITY = (4, 3, 0)

# Preference rankings (best first), assigned to voters in a repeating
# cycle: voter 1 gets the first ranking, voter 4 gets the first again.
# Library is the compromise: every voter ranks it first or second.
VOTE_PREFERENCE_PATTERN = (
    ("Park",    "Library", "Market"),
    ("Library", "Park",    "Market"),
    ("Market",  "Library", "Park"),
)


# ════════════════════════════════════════════════════════════════════
# Console
# ════════════════════════════════════════════════════════════════════
APP_TITLE = "GAME THEORY SHOWCASE"
APP_SUBTITLE = "ITC Mini-Project"
LINE_WIDTH = 60
DECIMALS = 2

# Tables of rounds and equilibria have one column per player for up to
# this many players. Larger groups get one column per action instead,
# showing how many players chose it.
MAX_PLAYER_COLUMNS = 4

# Explains each strategy in the simulation section.
STRATEGY_NOTES = {
    "Random": "every action is equally likely",
    "Fixed": "each player repeats one action",
    "Mixed": "each player uses the probabilities from section 3",
}

MENU_RUN_ALL = "7"
MENU_SETTINGS = "8"
MENU_EXIT = "0"

MENU_OPTIONS = {
    "1": PD_NAME,
    "2": BOS_NAME,
    "3": STAG_NAME,
    "4": MP_NAME,
    "5": TOC_NAME,
    "6": VOTE_NAME,
    MENU_RUN_ALL: "Run ALL games (full report)",
    MENU_SETTINGS: "Settings (rounds, seed)",
    MENU_EXIT: "Exit",
}

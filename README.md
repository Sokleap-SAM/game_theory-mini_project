# Game Theory Showcase

Game Theory mini-project, Institute of Technology of Cambodia.

A modular Python project that models six game theory scenarios and compares six decision rules.

- **Games:** Prisoner's Dilemma, Battle of the Sexes, Stag Hunt, Matching Pennies, Tragedy of the Commons (N players), Voting (N voters)
- **Strategies:** Random, Maximax, Maximin, Dominant, Pure Nash Equilibrium, Mixed Strategy

## Requirements

Python 3.10 or later. The project uses only the standard library.

## Run

```bash
python game_theory_showcase.py          # interactive menu
python game_theory_showcase.py --all    # full report for all six games
```

## Project structure

```
game_theory_showcase.py   entry point (menu and run-all)
elements/                 shared engine: players, games, strategies
games/                    one module per game
utils/                    constants, console output, helpers
```

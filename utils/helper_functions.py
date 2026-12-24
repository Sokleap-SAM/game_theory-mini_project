"""Small helpers: number formatting for the report, input checks for the menu."""

from fractions import Fraction
from typing import Iterable

from utils.constants import DECIMALS, EPSILON


# ── Number formatting ───────────────────────────────────────────────

def format_average(value: float) -> str:
    """Always show DECIMALS decimals: 5 -> "5.00"."""
    text = f"{value:.{DECIMALS}f}"
    return text.removeprefix("-") if float(text) == 0 else text  # never "-0.00"


def format_number(value: float) -> str:
    """Leave out zeros that add nothing: 5.0 -> "5", 7/3 -> "2.33"."""
    text = format_average(value)
    return text.rstrip("0").rstrip(".") if "." in text else text


def format_payoffs(payoffs: Iterable[float]) -> str:
    """One payoff per player: "(5, 3)"."""
    return "(" + ", ".join(format_number(p) for p in payoffs) + ")"


def _simple_fraction(value: float) -> str | None:
    """The value as text such as "5/7", or None if it is a whole number or
    is not a fraction with a denominator up to 100."""
    fraction = Fraction(value).limit_denominator(100)
    if fraction.denominator == 1 or abs(fraction - Fraction(value)) > EPSILON:
        return None
    return str(fraction)


def format_exact(value: float) -> str:
    """A payoff from theory, with its fraction if the decimals are rounded:
    15/7 -> "15/7 (2.14)", 3.5 -> "3.5"."""
    text = format_number(value)
    if abs(float(text) - value) <= EPSILON:
        return text
    fraction = _simple_fraction(value)
    return f"{fraction} ({text})" if fraction else text


def format_probability(value: float) -> str:
    """A probability as a fraction and a percentage: "5/7 (71.4%)"."""
    percent = f"{100 * value:.1f}".rstrip("0").rstrip(".") + "%"
    fraction = _simple_fraction(value)
    return f"{fraction} ({percent})" if fraction else percent


# ── User input ──────────────────────────────────────────────────────

def ask_choice(prompt: str, options: Iterable[str]) -> str:
    """Keep asking until the user types one of the options."""
    options = list(options)
    while True:
        choice = input(prompt).strip()
        if choice in options:
            return choice
        print(f"Please choose one of: {', '.join(options)}.")


def ask_int(prompt: str, minimum: int, maximum: int, default: int) -> int:
    """Keep asking until the user types a whole number in the range.

    Pressing Enter without typing anything gives the default.
    """
    while True:
        text = input(f"{prompt} ({minimum}-{maximum}) [{default}]: ").strip()
        if not text:
            return default
        try:
            number = int(text)
        except ValueError:
            number = None
        if number is not None and minimum <= number <= maximum:
            return number
        print(f"Please enter a whole number from {minimum} to {maximum}.")

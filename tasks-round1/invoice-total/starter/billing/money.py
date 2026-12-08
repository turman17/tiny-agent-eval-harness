"""Money helpers. Amounts are always integer cents."""


def to_cents(amount: str) -> int:
    """Parse a dollar string like "12.50" into cents (1250)."""
    dollars, _, cents = amount.strip().partition(".")
    if not dollars.isdigit() or (cents and not (cents.isdigit() and len(cents) <= 2)):
        raise ValueError(f"bad amount: {amount!r}")
    return int(dollars) * 100 + int(cents.ljust(2, "0") or 0)


def format_cents(cents: int) -> str:
    return f"${cents // 100}.{cents % 100:02d}"

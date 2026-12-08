from billing.discounts import DISCOUNTS, UnknownDiscount
from billing.money import to_cents


def _half_up(numerator: int, denominator: int) -> int:
    return (2 * numerator + denominator) // (2 * denominator)


def invoice_total(lines, discount_code=None) -> int:
    subtotal = 0
    for line in lines:
        qty = line["qty"]
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            raise ValueError(f"bad qty: {qty!r}")
        subtotal += qty * to_cents(line["unit_price"])
    amount = subtotal
    if discount_code is not None:
        code = discount_code.strip().upper()
        if code not in DISCOUNTS:
            raise UnknownDiscount(discount_code)
        kind, value = DISCOUNTS[code]
        off = _half_up(subtotal * value, 100) if kind == "percent" else value
        amount = max(0, subtotal - off)
    return amount + _half_up(amount * 825, 10000)

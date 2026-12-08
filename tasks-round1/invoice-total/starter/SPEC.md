# Invoice total

`invoice_total(lines, discount_code=None) -> int` returns the amount to charge, in integer cents.

1. `lines` is a list of dicts: `{"sku": "A-1", "qty": 2, "unit_price": "12.50"}`.
   `unit_price` is a string in dollars. `qty` must be a positive integer,
   otherwise raise `ValueError`. An empty list costs 0.
2. Subtotal = sum of `qty * unit_price` over all lines, in cents.
3. `discount_code` is optional. Codes are listed in `billing/discounts.py`.
   Match them case-insensitively, ignoring surrounding whitespace.
   An unknown code raises `billing.discounts.UnknownDiscount`.
   - A `percent` discount takes that percent of the subtotal,
     rounded half up to the cent (0.5 cent goes up).
   - A `fixed` discount takes that many cents.
   - A discount never makes the amount negative: the lowest it can go is 0.
4. Tax is 8.25% of the amount after the discount, rounded half up to the cent.
5. Total = amount after discount + tax.

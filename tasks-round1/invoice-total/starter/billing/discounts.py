"""Known discount codes: code -> (kind, value).

kind "percent": value is a percent of the subtotal.
kind "fixed":   value is an amount in cents.
"""


class UnknownDiscount(Exception):
    pass


DISCOUNTS = {
    "WELCOME10": ("percent", 10),
    "FIVEOFF": ("fixed", 500),
}

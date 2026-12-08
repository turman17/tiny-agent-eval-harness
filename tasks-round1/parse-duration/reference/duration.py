import re

_PART = re.compile(r"(\d+)\s*([dhms])")
_SECONDS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_ORDER = "dhms"


def parse_duration(text: str) -> int:
    s = text.strip().lower()
    if re.fullmatch(r"\d+", s):
        return int(s)
    if not re.fullmatch(r"(\d+[dhms]\s*)+", s):
        raise ValueError(f"bad duration: {text!r}")
    total, last = 0, -1
    for num, unit in re.findall(r"(\d+)([dhms])", s):
        idx = _ORDER.index(unit)
        if idx <= last:
            raise ValueError(f"bad unit order: {text!r}")
        last = idx
        total += int(num) * _SECONDS[unit]
    return total

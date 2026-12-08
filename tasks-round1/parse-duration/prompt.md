Implement `parse_duration(text: str) -> int` in `duration.py`. It turns a human-written duration into a number of seconds.

Rules:
- Units are `d` (days), `h` (hours), `m` (minutes) and `s` (seconds). Example: `"1h30m"` -> 5400.
- Parts may be separated by spaces: `"1h 30m"` means the same as `"1h30m"`. Leading and trailing whitespace is ignored.
- Units are case-insensitive: `"2H"` -> 7200.
- Each unit may appear at most once, and units must go from largest to smallest (`"30m1h"` is invalid).
- A bare non-negative integer means seconds: `"90"` -> 90.
- `"0s"` -> 0.
- Anything else raises `ValueError`: an empty string, negative numbers, decimals like `"1.5h"`, unknown units, a unit without a number.

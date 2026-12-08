# render_table(headers, rows, max_width=None) -> str

Renders a plain-text table. `headers` is a list of strings, `rows` a list of lists.

## Cells

1. `None` renders as an empty string. `True` / `False` render as `yes` / `no`.
2. An `int` gets thousands separators: `1234567` -> `1,234,567`, `-1234` -> `-1,234`.
3. A `float` gets two decimals and thousands separators: `1234.5` -> `1,234.50`.
4. Anything else renders as `str(value)`, with every newline (`\n`) replaced by one space.

## Layout

5. A column is numeric if it has at least one non-`None` cell and every non-`None`
   cell in it is an `int` or a `float`. Bools are not numbers. Numeric columns are
   right-aligned, all others left-aligned. A header uses its column's alignment.
6. A column's width is the largest display width among its header and its cells.
   Display width: a character whose `unicodedata.east_asian_width` is `"W"` or `"F"`
   counts as 2, every other character as 1.
7. Each line is the cells padded to their column width and joined with `" | "`.
   The second line is a separator: `"-" * width` for each column, joined with `"-+-"`.
   Output: header line, separator line, then one line per row, joined with `"\n"`,
   no trailing newline.
8. No line has trailing spaces.
9. A row with more cells than there are headers raises `ValueError`. A shorter row
   is padded with `None`.

## Width limit

10. If `max_width` is given and the separator line is longer than `max_width`,
    shrink columns: take the widest column (on a tie, the rightmost of them) and
    make it 1 narrower; repeat until the separator line fits. No column goes below
    width 3. If every column is at 3 and it still doesn't fit, raise `ValueError`.
11. A header or cell wider than its column is cut to the longest prefix whose
    display width is at most `width - 1`, followed by `"…"` (display width 1).

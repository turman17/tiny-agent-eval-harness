import unicodedata


def _w(text):
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)


def _cell(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, int):
        return f"{v:,}"
    if isinstance(v, float):
        return f"{v:,.2f}"
    return str(v).replace("\n", " ")


def _fit(text, width):
    if _w(text) <= width:
        return text
    out = ""
    for ch in text:
        if _w(out + ch) > width - 1:
            break
        out += ch
    return out + "…"


def render_table(headers, rows, max_width=None) -> str:
    n = len(headers)
    full = []
    for row in rows:
        if len(row) > n:
            raise ValueError("row has more cells than headers")
        full.append(list(row) + [None] * (n - len(row)))
    numeric = []
    for c in range(n):
        vals = [r[c] for r in full if r[c] is not None]
        numeric.append(bool(vals) and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals))
    text = [[_cell(v) for v in r] for r in full]
    widths = [max([_w(headers[c])] + [_w(r[c]) for r in text]) for c in range(n)]
    if max_width is not None:
        while sum(widths) + 3 * (n - 1) > max_width:
            widest = max(widths)
            if widest <= 3:
                raise ValueError("table can't fit max_width")
            c = max(i for i, w in enumerate(widths) if w == widest)
            widths[c] -= 1

    def line(cells):
        parts = []
        for c, t in enumerate(cells):
            t = _fit(t, widths[c])
            pad = " " * (widths[c] - _w(t))
            parts.append(pad + t if numeric[c] else t + pad)
        return " | ".join(parts).rstrip()

    out = [line(headers), "-+-".join("-" * w for w in widths)]
    out += [line(r) for r in text]
    return "\n".join(out)

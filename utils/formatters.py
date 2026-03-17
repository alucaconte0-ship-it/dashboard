def fmt_price(value):
    if value is None:
        return "—"
    return f"${value:,.2f}"


def fmt_pct(value):
    if value is None:
        return "—"
    return f"{value:.2f}%"


def fmt_large_num(value):
    if value is None:
        return "—"
    if value >= 1_000_000_000_000:
        return f"${value / 1_000_000_000_000:.2f}T"
    if value >= 1_000_000_000:
        return f"${value / 1_000_000_000:.2f}B"
    if value >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    return f"${value:,.0f}"


def color_metric(value, positive_good=True):
    if value is None:
        return "neutral"
    if value > 0:
        return "positive" if positive_good else "negative"
    if value < 0:
        return "negative" if positive_good else "positive"
    return "neutral"

"""Financial statement analysis with explicit missing-data handling."""

def ratio(numerator, denominator):
    """Return a ratio, or None when unavailable or undefined."""
    if numerator is None or denominator is None or denominator == 0:
        return None
    return numerator / denominator


def growth(current, prior):
    """Growth vs a positive comparable base; otherwise not meaningful."""
    return ratio(current - prior, prior) if current is not None and prior is not None and prior > 0 else None


def difference(a, b):
    return a - b if a is not None and b is not None else None


def calculate(row):
    """Amounts use consistent currency/scale; capex is positive cash outflow."""
    r = row.get
    fcf = difference(r("operating_cash_flow"), r("capital_expenditure"))
    net_debt = difference(r("debt"), r("cash"))
    return {
        "revenue": r("revenue"),
        "gross_margin": ratio(r("gross_profit"), r("revenue")),
        "operating_margin": ratio(r("operating_income"), r("revenue")),
        "net_margin": ratio(r("net_income"), r("revenue")),
        "fcf": fcf,
        "fcf_margin": ratio(fcf, r("revenue")),
        "net_debt": net_debt,
        "net_debt_to_ebitda": ratio(net_debt, r("ebitda")) if (r("ebitda") or 0) > 0 else None,
        "current_ratio": ratio(r("current_assets"), r("current_liabilities")),
    }


def analyze(current, prior):
    if (current["currency"], current["unit"], current["entity"]) != (prior["currency"], prior["unit"], prior["entity"]):
        raise ValueError("Statements must have matching entity, currency and units")
    if current["period_end"] <= prior["period_end"] or current["period_type"] != prior["period_type"]:
        raise ValueError("Supply chronological statements of comparable period type")
    now, then = calculate(current), calculate(prior)
    now["revenue_growth"] = growth(now["revenue"], then["revenue"])
    now["operating_margin_change"] = difference(now["operating_margin"], then["operating_margin"])
    now["fcf_growth"] = growth(now["fcf"], then["fcf"])
    return now

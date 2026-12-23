"""Compare like-for-like ETF total-return histories and normalized holdings."""
import math
import statistics
from datetime import date


def annualized_return(values):
    """Monthly total returns, decimal units, compounded and annualized."""
    if not values:
        return None
    if any(not math.isfinite(v) or v <= -1 for v in values):
        raise ValueError("Monthly returns must be finite and greater than -100%")
    return math.expm1(sum(math.log1p(v) for v in values) * 12 / len(values))


def annualized_volatility(values):
    return statistics.stdev(values) * math.sqrt(12) if len(values) >= 2 else None


def max_drawdown(values):
    wealth = peak = 1.0
    worst = 0.0
    for value in values:
        wealth *= 1 + value
        peak = max(peak, wealth)
        worst = min(worst, wealth / peak - 1)
    return worst if values else None


def overlap(a, b):
    """Portfolio-weight overlap; only valid for complete normalized portfolios."""
    for weights in (a, b):
        if any(not math.isfinite(v) or v < 0 for v in weights.values()) or not math.isclose(sum(weights.values()), 1, abs_tol=1e-6):
            raise ValueError("Holdings must be complete, nonnegative and sum to 1")
    return sum(min(a.get(k, 0), b.get(k, 0)) for k in set(a) | set(b))


def _month_number(s):
    d = date.fromisoformat(s)
    return d.year * 12 + d.month


def benchmark(funds, histories, holdings, target):
    lookup = {f["ticker"]: f for f in funds}
    anchor = lookup[target]
    cohort_keys = ("asset_class", "region", "style", "currency", "benchmark", "return_basis")
    eligible = [f for f in funds if all(f[k] == anchor[k] for k in cohort_keys)]
    excluded = sorted(set(lookup) - {f["ticker"] for f in eligible})
    index_key = anchor["benchmark"]
    maps = [histories[f["ticker"]] for f in eligible] + [histories[index_key]]
    common = sorted(set.intersection(*(set(m) for m in maps)))
    if len(common) < 12:
        raise ValueError("At least twelve common monthly observations are required")
    if any(_month_number(b) - _month_number(a) != 1 for a, b in zip(common, common[1:])):
        raise ValueError("Aligned monthly history contains gaps")
    index = [histories[index_key][d] for d in common]
    index_return = annualized_return(index)
    results = []
    for f in eligible:
        ticker = f["ticker"]
        values = [histories[ticker][d] for d in common]
        ann = annualized_return(values)
        active = [a - b for a, b in zip(values, index)]
        comparable_holdings = (f["holdings_as_of"] == anchor["holdings_as_of"] and
                               ticker in holdings and target in holdings)
        results.append({
            "ticker": ticker, "expense_ratio": f["expense_ratio"],
            "aum_millions": f["aum_millions"], "annualized_return": ann,
            "annualized_volatility": annualized_volatility(values),
            "max_drawdown": max_drawdown(values),
            "tracking_difference": ann - index_return,
            "tracking_error": annualized_volatility(active),
            "holdings_overlap": overlap(holdings[ticker], holdings[target]) if comparable_holdings else None,
        })
    return {"start": common[0], "end": common[-1], "months": len(common),
            "benchmark": index_key, "excluded": excluded,
            "peers": sorted(results, key=lambda x: (x["expense_ratio"], x["ticker"]))}

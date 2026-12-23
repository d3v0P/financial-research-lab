"""CLI: load supplied datasets and produce Markdown plus machine-readable JSON."""
import argparse
import csv
import json
from pathlib import Path
from metrics import analyze
from evidence import extract
from etf import benchmark


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_returns(path):
    result = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            series = result.setdefault(row["series"], {})
            if row["month_end"] in series:
                raise ValueError("Duplicate series/month observation")
            series[row["month_end"]] = float(row["total_return"])
    return result


def fmt(value, percent=False):
    if value is None:
        return "N/M"
    return f"{value:.2%}" if percent else f"{value:,.2f}"


def brief(data, output, target):
    statements = read_json(data / "statements.json")
    current, prior = sorted(statements, key=lambda x: x["period_end"], reverse=True)[:2]
    docs = read_json(data / "documents.json")
    findings = extract(docs)
    metrics = analyze(current, prior)
    peers = benchmark(read_json(data / "etfs.json"), read_returns(data / "monthly_returns.csv"),
                      read_json(data / "holdings.json"), target)
    report = {
        "dataset": "synthetic illustrative demo; not investment advice",
        "company": current["entity"], "current_statement": current["source_id"],
        "prior_statement": prior["source_id"], "metrics": metrics,
        "evidence": findings, "etf_benchmark": peers,
        "sources": [{k: doc[k] for k in ("id", "kind", "date", "title")} for doc in docs],
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "research_brief.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    lines = ["# Investment Research Brief", "", "**Illustrative synthetic data — not a live recommendation.**",
             "", f"## {current['entity']} | {current['period_end']}", "",
             f"Statement sources: {current['source_id']} / {prior['source_id']}. Amounts in {current['currency']} {current['unit']}.",
             "", "| Metric | Value |", "|---|---:|"]
    percent = {"gross_margin", "operating_margin", "net_margin", "fcf_margin", "revenue_growth", "operating_margin_change", "fcf_growth"}
    for key, value in metrics.items():
        display = f"{value*100:+.2f} pp" if key == "operating_margin_change" and value is not None else fmt(value, key in percent)
        lines.append(f"| {key.replace('_', ' ').title()} | {display} |")
    for category in ("growth driver", "investment risk", "macro context"):
        lines.extend(["", f"## Candidate {category.title()} Themes", ""])
        for e in findings:
            if e["category"] == category:
                lines.append(f"- **{e['theme']}** — “{e['excerpt']}” [{e['source_id']} ¶{e['passage']}; {e['date']}]")
        if not any(e["category"] == category for e in findings):
            lines.append("- No keyword evidence found.")
    lines.extend(["", "## ETF Peer Benchmarking", "",
                  f"Target: {target}; benchmark: {peers['benchmark']}; aligned monthly period ends: {peers['start']} to {peers['end']} ({peers['months']} months).",
                  f"Excluded (different mandate, currency, benchmark or return basis): {', '.join(peers['excluded']) or 'none'}.",
                  "Sorted by expense ratio, not investment merit.", "",
                  "| ETF | Fee | AUM (USD m) | Ann. return | Ann. vol. | Max DD | Tracking diff. | Tracking error | Holdings overlap |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for row in peers["peers"]:
        keys = ["annualized_return","annualized_volatility","max_drawdown","tracking_difference","tracking_error","holdings_overlap"]
        lines.append("| " + " | ".join([row["ticker"], fmt(row["expense_ratio"], True), fmt(row["aum_millions"])] + [fmt(row[k], True) for k in keys]) + " |")
    lines.extend(["", "## Analyst review checklist", "",
                  "- Validate statement figures and period comparability against filings.",
                  "- Read the full passages; a matched phrase is not evidence that the theme is positive, negative, material or causal.",
                  "- Check benchmark alignment, total-return conventions, holdings dates and fee methodology before drawing conclusions.",
                  "- Assess valuation, catalysts, liquidity, taxes and investor suitability separately.",
                  "", "## Source register", ""])
    lines.extend(f"- {d['id']}: {d['title']} ({d['kind']}, {d['date']}; documents.json)" for d in docs)
    lines.extend(["- Financial statements: statements.json (both statement IDs above).",
                  "- ETF inputs: etfs.json, monthly_returns.csv, holdings.json.", "",
                  "All sources are fictional fixtures created for this demonstration."])
    (output / "research_brief.md").write_text("\n".join(lines) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--target", default="DEMOA")
    args = parser.parse_args()
    brief(args.data, args.output, args.target)
    print(f"Research brief written to {args.output.resolve()}")


if __name__ == "__main__":
    main()

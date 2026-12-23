# Financial Research Lab

**[Launch the Adviser Research Workstation](https://d3v0p.github.io/financial-research-lab/)** · [Dashboard documentation](DASHBOARD.md)

The cross-asset workstation covers 19 real instruments: 15 listed ETFs/ETPs and four spot digital assets. It integrates dated issuer and macro observations, public Coinbase spot quote and price-history feeds, optional Twelve Data listed-market connectivity, model allocations, mandate checks, rebalancing, stress attribution, historical risk and downloadable adviser briefs. The original Python demonstration below retains synthetic fixtures for reproducible tests.

**A reproducible Python portfolio for investment research, financial statement analysis and ETF peer benchmarking.**

This project turns structured statements, earnings-call text, macroeconomic commentary and industry reports into an evidence-linked investment research brief. A separate ETF analytics module evaluates like-for-like funds using common return windows, cost, risk and holdings overlap.

[Read the demonstration brief](research_brief.md) · [Inspect the structured JSON](research_brief.json) · [Methodology](METHODOLOGY.md)

> All demo companies, ETFs, statements and returns are **synthetic**. This is an analytical prototype, not a trading signal or investment recommendation.

## Architecture

```mermaid
flowchart LR
    A[Financial statements] --> M[Financial metrics]
    B[Earnings transcripts] --> E[Source-linked theme extraction]
    C[Macro and industry reports] --> E
    D[ETF metadata and total returns] --> P[Aligned peer benchmarking]
    H[Portfolio holdings] --> P
    M --> R[Structured research brief]
    E --> R
    P --> R
    R --> J[JSON]
    R --> K[Markdown]
```

## What it demonstrates

| Workstream | Implementation | Output |
|---|---|---|
| Fundamental analysis | Revenue growth, profitability, free cash flow, liquidity and net leverage | Comparable financial metrics |
| Text research | Rule-based extraction across earnings, macro and industry text | Growth drivers, risks and macro evidence with source IDs and passage references |
| ETF analytics | Cohort selection by mandate, currency, benchmark and return basis | Annualized return, volatility, drawdown, tracking difference/error, fee and holdings overlap |
| Research automation | Command-line pipeline, deterministic fixtures, JSON and Markdown export | Reproducible analyst brief and auditable machine-readable data |
| Quality assurance | Unit and integration tests | Automated regression checks |

## Run the project

Requires Python 3.10+; no credentials, network access or external dependencies are needed.

```bash
python cli.py
python -m unittest discover -v
```

For alternative input files or a different target ETF:

```bash
python cli.py --data . --target DEMOB --output results
```

## Repository structure

```
metrics.py                # financial analysis
evidence.py               # explainable text extraction
etf.py                    # portfolio comparisons
cli.py                    # orchestration and report generation
test_research.py          # unit and integration tests
*.json / *.csv            # synthetic inputs and generated JSON
research_brief.md         # generated sample
METHODOLOGY.md            # calculation definitions and data contracts
```

## How an analyst would use it

1. Transcribe or export filing figures into the statement schema; ensure period comparability.
2. Paste permitted transcript, macro and industry excerpts into the document input, preserving dates and source identifiers.
3. Supply ETF metadata, monthly total returns and matching holdings as of the same date.
4. Generate the brief; check all source excerpts, investigate risks, and add an independent investment view.
5. Repeat whenever new filings or fund data arrive.

## Design choices and limitations

- Transparent, dependency-free rules give a reproducible baseline; text matches need analyst judgement and do not infer management sentiment, significance or causality.
- Inputs are normalized, not downloaded or parsed from arbitrary PDFs or filings. Live ingestion, table extraction, and optional LLM synthesis are potential extensions.
- ETF comparisons require contiguous shared monthly observations and a common benchmark; sample drawdown uses monthly observations, so intramonth losses can be missed.
- The sample data are invented; there is no performance backtest, security recommendation or claimed production deployment.
- This portfolio is an AI-assisted coding sample. The code, methodology and outputs should be reviewed and understood before use in an interview.

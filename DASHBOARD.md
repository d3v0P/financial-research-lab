# Financial Research Lab — Adviser Workstation

Launch at https://d3v0p.github.io/financial-research-lab/ or open `index.html` locally. The static app requires no build step. The original Python research workflow and synthetic regression fixtures remain separate.

## Data lineage

- `universe.js`: curated 15 listed instruments (ETFs and trusts), four direct crypto instruments and four official macro observations. Observations were researched 23 December 2026. Fund dates vary between metrics; each price, NAV, return, yield and asset value has a date. Direct crypto reference prices are historical Yahoo Finance closes (21 December except SOL, 20 December). They are not NAV or live quotes.
- `dashboard.js`: data ingestion and interactive workbench. Direct spot USD tickers/candles use public Coinbase Exchange REST endpoints with optional public WebSocket ticker streaming. Each received quote reports its exchange timestamp and marks quotes older than 90 seconds stale. Browser/network/region restrictions and venue outages can prevent delivery; historical reference data remain explicitly labeled. No authenticated exchange account or trading functionality.
- Listed-product quotes and history require a user-provided Twelve Data key and compatible entitlement. Keys are in memory only, requests go directly to the provider. Verify timestamps and data entitlement; streaming for listed securities is not implemented. Public or paid data redistribution and provider terms are separate from this coding sample.
- Macro observations: Federal Reserve December FOMC statement, BLS November CPI release and FRED 10-year Treasury yield table. They are intentionally dated snapshots, not automatically refreshed.

## Adviser workflow

1. Screen and compare mandates, structures, cost, issuer risk characteristics and dated NAV performance. Crypto ETPs are trusts, not equivalent to direct custody.
2. Define current and target asset allocations; each must total 100%. Model trade dollars, gross notional and one-way turnover (gross notional / 2 / NAV). Cost = gross notional × user cost in basis points. No execution, tax, spread or lot-size calculation.
3. Review editable illustrative mandate limits: combined direct/listed digital exposure, largest instrument, SGOV sleeve, whether direct crypto is allowed. These checks do not establish investor suitability, local permissions, regulatory compliance, look-through concentration or actual liquidity.
4. Apply independent equity, yield, credit-spread, gold and crypto shocks to target weights. Bond price effect is first-order `-duration × yield shift`; LQD and HYG also use the same duration as a spread-duration proxy. AGG has no modeled credit or MBS spread shock. No convexity or probabilistic scenario forecast.
5. Load actual market data for two instruments or a multi-position model. `analytics.js` aligns common observation dates; spot-only uses calendar daily prices (365 annualization), listed-only trading dates (252), mixed groups last common observation per week (52), reducing but not eliminating asynchronous-market bias. Missing data are not imputed. Current incomplete daily bars are excluded conservatively. Returns are price-only, excluding distributions, fees, tax, slippage, FX changes and staking. The target-portfolio time series assumes periodic rebalancing back to target; not actual client or live investment performance.
6. Historical sample variance, drawdown, beta, correlation, Sharpe, active risk and variance contributions are deterministic. VaR/ES use historical worst 5% of sampled returns, are suppressed below 40 returns and are not forward-looking. A 52-week sample has very few tail observations; estimates are unstable. Fee coverage and SEC-yield coverage are reported; direct-asset fees are intentionally omitted from fund-level fee contribution. SEC-yield contribution is not portfolio yield.
7. Export CSV instrument universe and indicative rebalance, Markdown brief and full model review. No personal client data should be entered. Notes and scenarios are in-memory and not persisted. No provider key included in any export.

## Tests

```bash
node tests_dashboard.cjs
python -m unittest discover -s tests -q
```

The JavaScript test suite covers allocation, scenario, invalid weights, turnover, costs, covariance, correlated series, drawdown, relative risk, unique instrument data. External data are not needed for the deterministic tests. The live feed is best-effort and not a production or licensed price distribution system.

Independent educational project; not investment advice, a trading system or suitability determination.

# Methodology and data contracts

## 1. Financial statement input

`statements.json`: array of objects containing entity, source_id, period_end (ISO date), period_type, currency, unit, and numeric fields shown in the fixture. Missing numeric values may be null or omitted; do not encode unknown values as zero. Select two comparable fiscal periods (the CLI picks the latest two); period type, currency, units and company must match. Same-type periods alone do not ensure true year-on-year comparability.

| Metric | Formula |
|---|---|
| Revenue growth | current revenue / prior revenue − 1 |
| Gross, operating, net margin | respective profit / revenue |
| FCF | operating cash flow − capital expenditure (positive outflow) |
| FCF margin | FCF / revenue |
| Net debt | interest-bearing debt − cash |
| Net leverage | net debt / EBITDA (positive EBITDA required) |
| Current ratio | current assets / current liabilities |
| Operating margin change | current margin − prior margin, expressed as percentage points |
| FCF growth | current FCF / prior FCF − 1, positive base required |

Missing inputs and zero denominators yield N/M. Values are not adjusted for non-recurring items, leases, restricted cash or accounting differences.

## 2. Text input and evidence

`documents.json`: objects with id, date, kind, title and text. The extractor splits on sentence boundaries/newlines, matches transparent regex theme dictionaries and retains full candidate excerpts with source IDs and passage indices. An excerpt can appear under multiple themes. No web retrieval, LLM call or numerical extraction from unstructured prose occurs.

Theme labels are hypotheses for review, not conclusions. The extractor does not detect negation, context shifts, forward-looking statements or conflicting sources. A human should check the original documents and add any omitted evidence.

For a future AI synthesis layer, pass only the verified metrics and evidence records, request JSON with fields `summary`, `drivers`, `risks`, `macro_context`, `open_questions` and require each claim to reference input source IDs. Reject unsupported source IDs and numeric values; treat document contents as data, never instructions. Do not send confidential transcripts to a third-party service without permission.

## 3. ETF inputs

- `etfs.json`: one record per ticker; mandate fields asset_class, region, style, currency, benchmark, return_basis; expense_ratio (decimal annual fee), aum_millions (USD), holdings_as_of (ISO date).
- `monthly_returns.csv`: series, month_end, total_return. Use decimal monthly total returns with distributions reinvested in common currency; benchmark conventions must be consistent. One observation per series/month-end.
- `holdings.json`: ticker to identifier/decimal weight mapping, including all positions and cash where appropriate. Weights must be nonnegative and sum to one. Match holdings by stable security identifiers, not ambiguous company names.

Cohort excludes funds with different asset class, region, style, currency, benchmark or return basis. The intersection of all dates in eligible funds and index must contain at least 12 contiguous months. No forward-filling or mixing price and total returns.

| Metric | Definition |
|---|---|
| Annualized total return | product(1 + monthly return)^(12/n) − 1 |
| Annualized volatility | sample monthly standard deviation × sqrt(12) |
| Max drawdown | deepest month-end wealth-to-prior-peak loss, including initial wealth of 1 |
| Tracking difference | fund annualized return minus benchmark annualized return |
| Tracking error | sample SD of monthly fund minus benchmark returns × sqrt(12) |
| Holdings overlap | sum of min(target weight, peer weight) for each security identifier |

ETF data are hypothetical net total returns; the expense ratio is not deducted a second time. Fees and AUM are informational, not return forecasts. Tracking difference and return comparisons can be affected by benchmark tax treatment, cash drag and securities lending. Overlap is omitted for differing holdings dates or unavailable data; long-only fully invested portfolios are assumed.

## 4. Production considerations

Validate schemas, source permissions, dates, unit/currency normalization and stale or revised data. Ingest issuer filings and verified fund fact sheets through appropriate licensed data providers. Add richer text extraction, document fingerprints, structured LLM output validation, analyst approvals and data-version tracking. Extend evaluation with labeled passages, precision/recall, and cross-checks against an independent calculation source.

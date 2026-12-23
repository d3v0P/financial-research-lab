# ETF Research Terminal

Launch the dashboard via GitHub Pages or open `index.html` locally. No build step or dependency installation is required. The static data layer contains nine real US-listed iShares ETFs and dated issuer observations retrieved on 23 December 2026. The original Python dataset remains synthetic and is intentionally separate.

## Live-data integration

The dashboard supports user-owned Twelve Data API keys. No keys are committed or persisted; requests go directly from the client to the provider. A compatible key is required to load current quotes and daily split-adjusted price bars. Quotes are not guaranteed exchange-real-time; entitlement, provider availability, browser CORS and market hours apply. Verify the data timestamps and terms before relying on it. If requests fail, issuer snapshots remain available, explicitly labeled, and the historical chart is not fabricated.

## Analytics

- Filter, search and sort the nine funds; download the dated fundamental snapshot.
- Compare peers by expense ratio, NAV return, SEC yield and fund assets, with benchmark and date cautions.
- Stress long-only allocations totaling 100% using an equity shock and first-order bond duration.
- Compare aligned daily market prices with normalized series, price returns, volatility, maximum drawdown and daily return correlation.
- Download fund research briefs with linked issuer evidence and qualitative exposure-based risk hypotheses.

All figures are USD. NAV total return is not the same as market-price return, which excludes distributions here. The dashboard is educational, not a trade execution or investment recommendation system. Source pages update over time, and fund observations can differ in date. The static snapshot does not self-refresh.

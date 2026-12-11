# Historical gold graph navigation (D04 candidate)

Gold & Budget Tracker now has **Previous period**, **Current period** and **Next period** below the 24 hours / 7 days / 30 days selectors. Each step selects a non-overlapping window of the chosen size. The displayed local date range identifies the window. Next stops at the current period; Previous stops once the earliest saved contribution in the selected realm/character scope is included. Switching period or character scope returns to current. Navigation is session-only, not a saved preference or a migration.

The graph uses a read-only snapshot of the same additive retained contributions as D03's accounting export. It preserves transactions, hour summaries and permanent day archives separately. Tooltips identify which recorded sources contributed. Transfers remain separate from income/spending. All totals, budget calculations, retention, export and Clear History behavior are unchanged.

## Honest precision and coverage

- A whole stored hour/day contributes once when it fits inside one displayed bucket.
- If an archive crosses the bucket boundary, the bucket is **unavailable (`?`)**. It has no plotted income/spending value. The addon never copies the full day into every hour, interpolates a fake hourly amount or repeats an overlapping saved aggregate in two exact daily bars.
- The tooltip explains that wider periods may be needed. A saved day from another timezone can cross current local day boundaries and remain unsplittable even in a daily graph.
- Hourly bins align to the epoch-hour boundaries used by stored hourly history. In a half-hour local zone their labels can read `05:30`, accurately describing the saved hour rather than pretending it began at `05:00`.
- Calendar-day boundaries use the client's local date/time functions, including 23/25-hour DST days. Stored archive ends are preserved.
- An empty bucket says **no saved observations / coverage unknown**. Zero recorded income does not prove no activity, continuous addon logging or complete history. Source precision is distinct from coverage completeness.
- Future-dated contributions are ignored and counted in the hint. The current period still extends to its normal end boundary, but its tooltip labels totals so far; no future earnings are invented.
- Corrupt/unrepresentable history/date ranges show an unavailable explanation. The source history is retained. Extremely old native-client date limitations can require returning to Current period; All totals and CSV remain separate accounting views.

`ns.GoldTrendBins(period, charOnly, now, page)` retains its first return (bins) and adds metadata as the second return. `page=0` is current; positive pages go backward. Bin `available=false` means `inc/exp/net/transferIn/transferOut` are nil, with `coverage` explaining the limitation. Exact known contained contributions are retained separately as `knownInc/knownExp` for diagnostics, never presented as full totals. `precision` identifies transaction/hour/day evidence. `no_records` retains recorded zero totals but admits unknown coverage.

Metadata includes actual page, earliest scoped record, range, Previous/Next availability, unavailable/no-record counts and ignored future records. Requested pages are clamped to saved scope. No recovery/import or source schema is added. D03 backup/recovery integration remains partial and does not become complete merely because navigation exists.

Automated checks drive actual pooled controls and tooltips, verify non-overlapping windows, account scopes, exact mixed-tier sums, no archived-day hourly fabrication, timezone-shifted boundaries, half-hour zones, 23/25-hour IANA fixtures, no future pages, read-only history and stable widget counts. **Live WoW font/layout, large-history performance and native timezone/client checks remain NOT RUN.**

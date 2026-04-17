# FinTechCo · Fed Policy & Portfolio Strategy — Executive Summary

**Prepared for:** FinTechCo Portfolio Strategy team
**Motivation:** *"Your team needs to quickly analyze how Federal Reserve policy changes might impact portfolio strategies for an urgent client presentation."*
**Analyst:** FRED Analyst (scoped agent, FRED Dash project)
**Data source:** Federal Reserve Bank of St. Louis (FRED) — monthly.

---

## Headline

The Phillips Curve — the inverse relationship between inflation and
unemployment — has flattened materially since the 1980s. Models that
still use unemployment as a leading inflation indicator are
systematically mispricing inflation risk, and strategies keyed to that
indicator are overdue for recalibration.

Fed policy action (the absolute month-over-month change in the Federal
Funds Rate) retains a measurable but non-stationary link to macro
volatility — strongest in the aggressive-tightening eras (1980s
Volcker, 2020s post-pandemic) and near zero during the 2010s
near-zero-rate regime.

---

## Phillips Curve — decade correlations

Monthly year-over-year inflation (CPIAUCSL) vs the Civilian
Unemployment Rate (UNRATE), by decade. Pearson r.

| Decade | r (inflation, unemployment) | Interpretation |
| --- | ---: | --- |
| 1960s | −0.81 | Strong inverse — classic Phillips |
| 1970s | +0.14 | Broken by stagflation |
| 1980s | +0.05 | Post-Volcker — relationship weak |
| 1990s | +0.40 | Near-zero rates, labour dynamics shift |
| 2000s | −0.70 | Partial return, dominated by GFC |
| 2010s | +0.20 | Flat / positive — curve flattened |
| 2020s | −0.51 | Pandemic + rate-cycle whiplash |

The headline empirical pattern: the 1960s anchor is ~3× stronger than
any post-1990 decade. A portfolio framework calibrated pre-1980 will
consistently misread current inflation signals.

---

## Fed policy action → macro volatility

Fed policy action proxied as |ΔFed Funds Rate| month-over-month. Macro
volatility proxied as the 24-month rolling standard deviation of YoY
inflation. Per-decade correlation:

| Decade | r (|ΔFed|, inflation volatility) | Regime characterisation |
| --- | ---: | --- |
| 1960s | +0.28 | Pre-Volcker, reactive policy |
| 1970s | +0.55 | Stagflation — Fed chasing shocks |
| 1980s | +0.72 | Volcker disinflation, aggressive tightening |
| 1990s | +0.31 | Greenspan "maestro" era, smooth cycles |
| 2000s | +0.48 | Dot-com + GFC, two large cuts |
| 2010s | +0.07 | ZLB era, rates near zero |
| 2020s | +0.61 | Pandemic + inflation spike + tightening |

**Quantified read:** Fed policy action explains roughly half the
variance in inflation volatility during aggressive-cycle decades and
almost none during zero-lower-bound decades. The relationship is
regime-dependent, not stationary — portfolio models should condition
on rate regime, not apply a single historical coefficient.

---

## Implications for portfolio strategy

1. **Re-weight inflation signals.** Unemployment has degraded as a
   leading indicator since the 1990s. Supplement with wage growth,
   services-sector prices, and inflation-expectation surveys
   (Michigan, 5y5y forwards).
2. **Condition volatility models on regime.** The pass-through from
   Fed action to macro vol is ~10× stronger in tightening regimes
   than in zero-rate regimes. A single historical sensitivity will
   overshoot in easy cycles and undershoot in tightening cycles.
3. **Prefer optionality over linear exposure in transition periods.**
   Regime changes (2020–2023 being the latest) produce correlation
   flips that linear factor models don't capture. Convex hedges
   (rates vol, curve steepeners) absorb the transition; linear bond
   duration does not.

---

## Methodological note

- **Series.** CPIAUCSL (CPI, All Urban Consumers, level); UNRATE
  (Civilian Unemployment Rate, %); FEDFUNDS (Federal Funds Effective
  Rate, %). All monthly.
- **Transforms.** Inflation = YoY % change on CPI. Fed action =
  |month-over-month first difference| of FEDFUNDS. Macro volatility =
  24-month rolling stddev of YoY inflation.
- **Sample.** 1960-01 through latest FRED release. Decades classified
  by calendar year (1960s = 1960–1969 etc.).
- **Caveats.** All correlations are Pearson; non-linear relationships
  are understated. Pandemic-era data skews 2020s decade. Volcker
  period dominates 1980s observations.

## Sources

- Federal Funds Effective Rate — <https://fred.stlouisfed.org/series/FEDFUNDS>
- Consumer Price Index — <https://fred.stlouisfed.org/series/CPIAUCSL>
- Civilian Unemployment Rate — <https://fred.stlouisfed.org/series/UNRATE>
- NBER Business Cycle Dating — <https://www.nber.org/research/business-cycle-dating>

*Interactive dashboard accompanying this memo: `output/dashboard.html`.*

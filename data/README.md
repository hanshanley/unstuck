# Pilot data and measurement

`raw/` retains complete source responses, including monthly observations that
are not used in the annual pilot. `raw/manifest.json` records request parameters,
retrieval times, source rights, file sizes, and SHA-256 hashes. The EIA Excel
exports preserve release metadata; the PDF tables preserve methodology footnotes.
No API key or private data is needed.

`processed/` contains complete normalized histories for the selected measures.
Its manifest records source-manifest and transformation-code hashes, row counts,
coverage, units, and missing values. Blank numeric cells mean unavailable, never
zero. The source vintages may contain preliminary or revised observations.

| File | Population, units, and transformation |
| --- | --- |
| `productivity_annual.csv` | U.S. nonfarm business output per hour, index 2017=100, BLS `PRS85006093`. Uses official annual `Q05` observations, not an average of available quarters. |
| `productivity_quarterly.csv` | The same seasonally adjusted index, retaining individual quarters and BLS revision footnotes. Partial years are not annualized into annual observations. |
| `cpi_annual.csv` | BLS `CUUR0000SA0`, all-items CPI-U, U.S. city average, not seasonally adjusted, index 1982-84=100. Uses published `M13` annual observations. |
| `electricity_generation_annual.csv` | All series in EIA MER Table 7.2a, annual `YYYY13` records. Source million kWh equals GWh. Negative pumped-storage net generation is retained. |
| `electricity_mix_annual.csv` | Wind plus utility-scale solar generation divided by the matching table's total generation, multiplied by 100. Numerator and denominator both exclude small-scale solar. Missing components leave the share blank. |
| `electricity_prices_annual.csv` | All customer-sector series in EIA MER Table 9.8, annual `YYYY13` prices, nominal cents/kWh including taxes. These are published annual revenue/sales measures, not arithmetic means of monthly prices. |
| `residential_electricity_annual.csv` | Residential series `ESRCUUS`, joined to CPI-U by year. Real price = nominal price x CPI in base year / CPI in observation year. The base is the latest common observed annual year and is recorded in every row. Missing deflators preserve the price row but leave real price blank. |
| `sequencing_costs.csv` | Every observation in the NHGRI May 2022 workbook, with original dates and unrounded production costs in nominal USD. Excel dates are decoded using the workbook's own date system. |

## Interpretation limits

- EIA's solar column is utility-scale solar, not all rooftop and utility solar.
  See the archived Table 7.2a PDF footnote and
  https://www.eia.gov/totalenergy/data/monthly/pdf/sec7_5.pdf.
- Generation coverage expands in 1989 from electric utilities to independent
  producers and commercial/industrial plants (hydroelectric coverage already
  included industrial plants). The pilot generation chart starts in 1990;
  earlier raw and normalized observations remain available, not spliced away.
- Generation is delivered energy, not installed capacity. This measure tests
  deployment, not the cost or causal effect of a particular generating source.
- A retail unit price is not a household bill, a fixed-usage tariff, or an
  affordability measure relative to income. CPI deflation supplies a general
  purchasing-power comparison, not a generation-cost estimate.
- EIA's retail-price coverage changes from selected private utilities before
  1984 to a utility census, and adds retail energy service providers in 1996.
  The chart marks the 1996 coverage change with a dotted link; its headline
  2011-to-2025 comparison uses the later coverage throughout. Commercial and
  industrial sector definitions also change in 2003. The complete historical
  table is retained with these qualifications, not treated as an unchanged
  sample. See the archived Table 9.8 PDF.
- Sequencing production costs omit downstream interpretation and many clinical
  costs. NHGRI changes from Sanger to next-generation sequencing in January
  2008, with different coverage assumptions. The series ends in May 2022 and
  must not be presented as a current clinical sequencing quote. See
  https://www.genome.gov/about-genomics/fact-sheets/DNA-Sequencing-Costs-Data.
- Labor productivity includes capital deepening and many non-technological
  influences. It is not total factor productivity, a living-standards measure,
  or a causal estimate of AI's contribution.
- Source releases can revise history. Rebuilding is offline and deterministic;
  `fetch --refresh` deliberately replaces the current vintage. Commit the
  existing milestone before refreshing so Git preserves the prior vintage.

## Reproduction

From the repository root, using Python 3.12 or newer:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m unstuck verify
.venv/bin/python -m unstuck build
.venv/bin/python -m unstuck analyze
.venv/bin/python -m unstuck charts
.venv/bin/python -m unstuck bundle
.venv/bin/python -m unstuck verify
.venv/bin/python -m pytest
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

All raw inputs are included for an offline rebuild. To retrieve newer public
observations, run `.venv/bin/python -m unstuck fetch --refresh`, rebuild, and review
the resulting source and coverage changes before publishing conclusions.

`reports/` contains the descriptive pilot, its exact comparisons, and the
evidence-gap matrix. `publication/` contains warm-paper charts and article-page
copies, exact plotted CSVs, captions/alt text, and 1200/640-pixel previews whose
source-image hashes are verified. The local `unstuck/vizstyle.py` follows the
UK Decline house style: centered headings, serif type, direct labels, italic
source notes and 200-DPI tight exports. `page_background/` uses `#F5F5F5`;
the existing `marginoferror/` paper variant is retained. Non-background SVG
content and all non-background PNG pixels are checked for equality across
variants, including transparency and dimensions. Inspect the exported images as well as running
the automated text-bound and hash checks before publishing a new vintage.

`downloads/unstuck-pilot.zip` contains complete source responses and all analysis
inputs, outputs, and code. Its separate manifest checks every archived member
against the working files; it is not a metadata-only download.

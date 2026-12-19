# Pilot data and measurement

`raw/` retains complete source responses, including monthly observations that
are not used in the annual pilot, and complete cached cell values of the three
queried Berkeley Lab workbook sheets. `raw/manifest.json` records request parameters,
retrieval times, source rights, file sizes, and SHA-256 hashes. The EIA Excel
exports preserve release metadata; the PDF tables preserve methodology footnotes.
No API key or private data is needed.

Berkeley Lab's full 62,885,230-byte workbook remains available from its official
URL below and in the ignored `data/cache/` after acquisition. To avoid duplicating
unrelated worksheets in Git, the replayable bundle retains every row and column
of `Introduction`, `CapEx Trend (PV-only)`, and `LCOE Trend (PV only)`, including
headers, sample counts, regional LCOE tables, notes and CC BY 4.0 attribution.
The manifest and sheet capture retain the original workbook's SHA-256 and size;
the smaller capture has its own separate hash. These are complete queried
source sheets, not a metadata-only substitute. An offline rebuild needs no
external workbook. `fetch --refresh` reacquires and recaptures it from:

https://eta-publications.lbl.gov/sites/default/files/2026-10/utility_scale_solar_2026_edition_datafile.xlsx

Berkeley Lab's *Utility-Scale Solar, 2026 Data Update* is credited to Joachim
Seel, Julie Mulvaney Kemp and coauthors, and The Regents of the University of
California / LBNL, under CC BY 4.0:
https://creativecommons.org/licenses/by/4.0/.
The Introduction capture retains the original attribution and notice. Our
changes are extraction to JSON, normalization to CSV, comparisons and figures;
published numeric values are not rounded during extraction. Cached workbook
formula results are retained as source values, not independently recomputed.
The offline replay reproduces our analysis, not Berkeley Lab's full LCOE model.

`processed/` contains complete normalized histories for the selected measures.
Its manifest records source-manifest and transformation-code hashes, row counts,
coverage, units, and missing values. Blank numeric cells mean unavailable, never
zero. The source vintages may contain preliminary or revised observations.
Git attributes preserve raw provider bytes rather than normalize their line
endings or whitespace; those bytes are part of the archived source checksum.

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
| `total_factor_productivity_annual.csv` | BLS private nonfarm business TFP, index 2017=100, not seasonally adjusted, via FRED `MFPNFBS`. Full 1948-2025 history; every 1987-2025 observation is checked against BLS `MPU4910012` to its three-decimal publication precision. Direct-validation source IDs identify the overlapping rows. |
| `cancer_mortality_annual.csv` | Observed U.S. all-cancer mortality, all races and both sexes, deaths per 100,000, standardized to the 2000 U.S. population; 1975-2024. The publisher's modeled trend is retained in a separately named column and never substituted for observations. Neither incidence/survival columns nor 2026 headline projections are used. |
| `solar_capex_annual.csv` | LBNL PV-only sampled plants larger than 5 MWac, by commercial operation year. Published capacity-weighted mean costs in 2025 USD/Wac and USD/Wdc, with separate AC/DC sample counts and capacities. The DC median and 20th/80th percentiles are source summaries, not confidence intervals. |
| `solar_lcoe_estimates_annual.csv` | LBNL generation-weighted modeled LCOE, 2025 USD/MWh, with and without tax credits. These use observed project inputs plus financial/performance assumptions; they are not observed lifetime energy prices. |
| `real_gdp_per_capita_annual.csv` | Analyst-derived annual BEA real GDP/person: `GDPCA` (billions of chained 2017 USD) x 1,000,000 / `B230RC0A052NBEA` (population in thousands), joined by exact calendar year. Both source histories begin in 1929; the study/figure starts in 1945. Not median income, productivity per hour or an independently published annual per-capita series. |
| `life_expectancy_annual.csv` | NCHS *United States Life Tables, 2024*, Table 19, PDF pages 50-52. Period life expectancy at birth for all races/origins and both sexes; male/female columns retained for validation. Source history is 1900-2024; before 1929 the geography is death-registration states, not the whole country. The study starts in 1945. |
| `postwar_energy_annual.csv` | A 1945-framed outer join. EIA total net generation starts in 1949; residential prices in 1960. GWh x 1,000 / same-year BEA population in thousands gives kWh/person. Plot MWh/person = kWh/person / 1,000. Unavailable early energy values stay blank, not zero. |
| `industry_productivity_annual.csv` | Every industry/year in the current BEA-BLS integrated account: 63 industries, 1997-2024. Integrated TFP, gross output/hour, real output, hours and labor-input indexes use 2017=100. Nominal value added is in millions of current dollars. |
| `industry_growth_contributions_annual.csv` | All source-published components of contributions to aggregate real value-added growth, 1998-2024, including the account-wide total. Contributions are pp; the total economy's value-added growth is percent. Component parents/levels preserve capital and labor detail without double-counting it. |
| `sector_growth_contributions_annual.csv` | Twenty non-overlapping groups of the 63 industries. Only additive nominal value added, its same-account shares and published growth contributions are summed. There is deliberately no aggregated sector TFP index. Baseline 1997 has no growth contribution and stays blank. |
| `sector_industry_map.csv` | Complete publisher production-account concordance, explicit description aliases, broad-sector assignments and selected measurement-caution flags. Codes and original concordance descriptions are retained rather than fuzzy-matched. |
| `sector_historical_contributions.csv` | Published Table 11.7 period averages for nine broad groups, 1947-2016, in the experimental 2020 research vintage. This is separate from the current 1997-2024 data. |
| `sector_data_checks.csv` | Source unit/rounding checks, within-industry accounting equations, and industry/group-to-aggregate reconciliations. These validate internal accounting, not economic causality or the model's truth. |
| `construction_time_annual.csv` | Census/HUD published national one-unit total, average start-to-completion months, completion-year cohorts in permit-issuing places, 1971-2025. Includes built-for-rent units; not a subgroup mean. |
| `airline_fares_annual.csv` | BLS published M13 airline-fare CPI divided by same-year all-items CPI and rebased 2011=100, 1964-2025. Both published indexes, monthly availability, original missing-month notes and source IDs are retained. |
| `computer_investment_prices_annual.csv` | BEA annual quality-adjusted computers/peripherals private fixed-investment chained price index, 2017=100, 1959-2025, via FRED. No CPI deflation or inference about AI capability. |
| `census_median_income_moe.csv` | Census P60 Table 2: real median household money income in 2025 dollars with the published 90% margin of error, 1967-2025. Standard error = MOE / 1.645. `method_vintage` separates the current method (2017 on), redesigned questions with legacy processing (2013-2017) and legacy questions; the duplicated 2013 and 2017 rows are the published overlaps used to bridge breaks. |
| `census_income_method_bridges.csv` | The two published Census method overlaps (2013, 2017): the same year's median under the newer and older methods and the percentage method effect. The build fails unless these equal -0.38% (2017) and +3.17% (2013). Used only to chain the 2011 baseline, never to edit observations. |
| `fda_new_molecular_entities_annual.csv` | FDA History Office counts of new molecular entities and all NDA approvals by year, 1938-2022. `comparability_period` records definition changes in 1951 (source), 1977 (fiscal to calendar years) and 2004 (biologics included). Years without a published count stay blank. |
| `launch_cost_vehicles.csv` | CSIS Aerospace Security Project estimates via Our World in Data: one row per vehicle at its first successful launch year, dedicated-launch cost per kg to low Earth orbit in constant 2021 USD, with CSIS payload class. Estimates per vehicle, not transacted prices over time. |
| `ml_hardware_price_performance.csv` | Epoch AI machine-learning hardware (CC BY 4.0), accelerators with a known release price: peak FP32 FLOP/s and Epoch's best-precision price-performance per nominal release-price dollar. Peak theoretical throughput, not delivered performance. |
| `peer_median_income_pip.csv` | World Bank PIP median income or consumption per person per day, 2021 PPP USD, via Our World in Data, by country, year and survey comparability spell. Only income-based spells are used for comparisons; spells are never bridged. |
| `technology_series.csv` | The technology frontier panel: one row per series-year in native units, for the 13 series registered in `research/technology.toml`. World series are the Our World in Data "World" entity. AI training compute is the largest notable model published each year; launch cost is the cheapest vehicle flown by that year; sequencing cost is the cheapest observation each year deflated by annual CPI-U to the latest CPI year. Preliminary values are flagged, not dropped. |
| `fossil_heat_rate_annual.csv` | U.S. electric power sector fossil fuel input (EIA MER Table 2.6, `FFEIBUS`, trillion Btu) divided by coal, petroleum and natural gas net generation (Table 7.2b), Btu per kWh, 1949 onward. "Other fossil gases" generation is reported only from 1989 and is under 0.1% of fossil generation, so it is excluded in every year. The build fails unless the 1949 value is near EIA's published 15,033 Btu/kWh. |
| `real_rd_annual.csv` | BEA real gross domestic product: research and development (`Y694RX1A020NBEA`), billions of chained 2017 USD, 1929 onward, via FRED. |

## Sector comparisons

The [sector report](../sectors/README.md) retains all 63 current industries in
20 non-overlapping major groups. The current source was released April 27,
2026, covers 1997-2024 and reflects the September 2025 industry-accounts update.
It is not the same vintage as every macro series in the main report.

**Integrated TFP and labor productivity are not the official BLS measures.**
The integrated account uses gross output rather than the official sectoral
output concept, and includes nonmarket activities needed for a whole-economy
account. Integrated labor productivity is gross output/hour, not value added/hour.
The pipeline checks that relation for every available industry/year within the
precision of the published three-decimal indexes. Output quality, prices,
utilization and nonmarket measurement affect interpretation; negative measured
TFP is not a direct finding of poorer health, education or technology.

Within-industry rates are compound annual growth rates of the source indexes.
Broad-sector figures instead sum **source-published additive contributions**
and average their annual pp values over the named window. A 2011-2019 index
comparison uses 2011 and 2019 levels; its contribution comparison uses the eight
annual contributions for 2012-2019. It is not a compound growth rate or an
arithmetic average of industry indexes. Capital/labor details are children of
their parent totals and are not added a second time.

Nominal economic shares use the same account's value-added denominator, not
gross output, latest macro GDP, or real-output shares. Missing members are not
treated as zero and incomplete shares are not silently reweighted. The report's
counts of industries with positive/higher measured growth are unweighted counts,
not significance tests, economic contributions or a societal progress index.

The 2020 research files extend historical context to 1947, but their notes
explicitly warn that quality is significantly lower because of assumptions
needed for the long history. Their nine source-defined broad groups and period
averages are retained as a separate vintage. They are never appended or rebased
to claim a harmonized 1947-2024 account. This preserves the study's 1945 frame
without inventing 1945 sector observations or hiding classification changes.

Sources and original methods:
https://www.bea.gov/data/special-topics/integrated-industry-level-production-account-klems
https://apps.bea.gov/scb/issues/2026/04-april/0426-integrated-industry-level-production.htm

## The 1945 frame

The study starts in 1945, while each measure retains its actual source coverage.
GDP and life-table estimates support a genuine 1945 observation; labor
productivity begins in 1947 and TFP in 1948. Later technologies and series are
not backcast, copied from their first measured year or spliced to unlike
proxies. `reports/historical_coverage.csv` records first source period,
analysed-from date, endpoint, density and qualifications. Growth curves require
lookback years and can start later than their underlying annual levels.

The GDP-based context is already inflation-adjusted national-accounts output;
no extra CPI deflation or currency conversion is applied. Its 1945 wartime base
is not a neutral peacetime benchmark. The report therefore gives 1947 and 1950
endpoint sensitivities, explicitly as exploratory comparisons rather than
estimated structural breaks or preregistered tests.

Life expectancy comes from a single current NCHS historical compilation, not a
splice between the retired 2018 dashboard and later reports. The PDF parser
anchors the national both-sexes columns, retains page and year flags, and does
not skip suppressed national cells to take a later racial subgroup's values.
Every postwar year from 1945 through 2024 must be present. The source documents
changes including Alaska/Hawaii coverage, exclusion of nonresident deaths from
1970 and complete life-table construction from 1997. Marked connectors identify
the latter two changes; the full publisher notes remain in the archived PDF.

Period life expectancy applies one year's mortality rates throughout a
hypothetical cohort. It is not observed individual lifespans or a forecast of
how long babies born that year will live. Source:
https://www.cdc.gov/nchs/data/nvsr/nvsr75/nvsr75-05.pdf.

## CPI monthly availability

Published `M13` annual indexes remain the deflators: they are never replaced by
an analyst average of whatever monthly data happen to be present. The annual
CPI table records available monthly observations, missing month codes and
their source footnotes. In **2025 October is unavailable because of the lapse
in appropriations**, leaving 11 available monthly indexes. That qualification
is propagated into real-price data, captions and the report, with the 2024
12-month-coverage endpoint shown as a sensitivity. It does not imply missing
EIA retail prices, and no October CPI is imputed.

## Direct sector outcomes and prices

The sector report pairs accounting evidence with three deliberately distinct
outcomes; they are not averaged into a progress score.

`construction_time_annual.csv` retains the Census/HUD Survey of Construction
published national **one-unit total**, 1971-2025, including built-for-rent units
not displayed separately. It is not the mean of the builder-type columns.
These are new private buildings in permit-issuing places, classified by
**completion year**, not a start cohort or all U.S. construction. Mean months
from start to completion exclude permitting/pre-start delay. Size, mix,
weather, financing and capacity also matter. Census observes months, not exact
days: same-month completion is assigned one month, next-month completion 1.5,
and second-month completion 2.5. The complete regional workbook and methods
page are archived. The RSE row refers to the latest year, not a historical
uncertainty series; it is not misread as another observation or copied to every
year. No significance test of annual differences is claimed. Source:
https://www.census.gov/construction/nrc/data/time.html.

`airline_fares_annual.csv` uses BLS's **published M13 annual indexes** for
CUUR0000SETG01, not an average of available monthly fare prices. The relative
price is `100 * (fare_t / CPI_t) / (fare_2011 / CPI_2011)`, joining the same
year's all-items CUUR0000SA0. Missing deflators leave missing relative prices.
Annual fare observations start in 1964; early monthly sampling is sparse.
Both series lack October 2025, with the original lapse-in-appropriations
footnotes and monthly availability retained. The official annual values are
used without imputing October; the report also shows the 2024 endpoint with
12 available monthly observations. This measures fares relative to the
general consumer-price level, not dollars/trip, passenger-mile cost, a live
quote, travel time, income affordability or all transport. Competition,
regulation, fuel, tax and service changes preclude a causal innovation claim.
The historical ratio retains published CPI methods, not a constant-method
backcast. Current BLS fares include applicable taxes, fuel/airport/security
fees and a first checked bag for a carrier-specific share of quotes. Carry-on
and extra checked bags and frequent-flyer discounts are not tracked. These
definitions qualify the consumer-price measure; they do not turn it into a
fixed-service journey-cost measure. Method reference:
https://www.bls.gov/cpi/factsheets/airline-fares.htm.

`computer_investment_prices_annual.csv` retains the complete BEA annual chained
price index B935RG3A086NBEA, distributed by FRED, 1959-2025, **2017=100**. The
chart is logarithmic and applies no CPI deflation. This is a quality-adjusted
private fixed-investment price measure for computers/peripherals, not retail
dollars, fixed-task compute per dollar, frontier GPU pricing, software
capability or AI adoption. Long historical declines are not extrapolated into
the nearly flat 2011-2025 nominal-index window. Source:
https://fred.stlouisfed.org/series/B935RG3A086NBEA.

These sources begin after 1945 and are never backfilled. All source responses,
not metadata alone, and all plotted data are in the complete download.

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
- TFP adjusts for combined capital and labor inputs, but is not pure technology.
  The private nonfarm TFP sector and nonfarm business labor-productivity sector
  have different coverage. Do not treat their difference as an exact accounting
  decomposition. BLS's API starts in 1987; the FRED-distributed BLS history links
  earlier SIC data to NAICS data around 1987. Source agreement is checked over
  all 39 overlapping years, not assumed from the series name.
- Cancer mortality is a population outcome, not a patient survival percentage
  or a causal estimate of genomics. Prevention, tobacco use, screening,
  treatment, coding and other factors affect it. Historical cause-of-death
  coding changes can affect long comparisons. The main 2011-onward window
  uses the later coding era. Age-adjustment methodology:
  https://seer.cancer.gov/stdpopulations/2000stdpop-use.html.
- Solar capital costs refer to changing project samples and compositions, not
  a fixed panel. DC and AC watt bases are not interchangeable; 2025 DC costs
  cover 178 projects versus 181 on the AC basis. Early 2007-2009 samples have
  only one or two projects. LBNL flags 2024-2025 costs as preliminary and
  potentially unrepresentative of final EIA data; both years are retained with
  explicit flags. Real cost bases are the publisher's, not a new CPI conversion.
- LCOE without ITC/PTC still includes MACRS depreciation benefits; it must not
  be called subsidy-free. Model-based LCOE is separate from observed plant
  installation costs and retail prices. It does not include all grid, storage,
  balancing and firm-power delivery costs. Source and methods:
  https://energyanalysis.lbl.gov/publications/us-utility-scale-solar-2026-edition.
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

The complete download, `unstuck-pilot.zip`, contains complete source responses and
all analysis inputs, outputs, code and figures; it is not a metadata-only download.
It is published as a GitHub Release asset:
https://github.com/hanshanley/unstuck/releases/latest/download/unstuck-pilot.zip.
The committed `downloads/manifest.json` records the archive's SHA-256, size and every
member's hash, so a checkout can verify all members without the binary in Git history.
`python -m unstuck bundle` rebuilds the archive locally and `python -m unstuck.replay`
regenerates it from an extracted copy.

## Holistic outcome and benchmark additions

| File | Definition and scope |
| --- | --- |
| `household_income_annual.csv` | Census household money income before taxes, via FRED, 1984-2025. Both published nominal and real medians are retained. The current real series is in **2025 C-CPI-U dollars**: C-CPI-U from 2000, R-CPI-U-RS before 2000. It is not equivalised disposable income or individual earnings. |
| `household_inequality_annual.csv` | Published Census household money-income Gini, 1967-2025, coefficient **0-1**, not a percentage. Older collection/processing methods are not harmonised by us. |
| `electricity_affordability_benchmark.csv` | Same-year nominal EIA residential unit price times a **fixed 10,000 kWh annual benchmark**, divided by nominal median household income. This is an illustration, not observed bills, tariffs, median household energy burden or a distributional affordability estimate. No incompatible real deflators are divided. |
| `agricultural_productivity_annual.csv` | Every Table 1 farm output/input/TFP index, USDA ERS June 2026 national account, 1948-2023, **2015=1**. Published five-decimal values are retained. The complete Table 1a price/implicit-quantity workbook is also archived; it is not used to invent a new food-price measure. |
| `electricity_reliability_annual.csv` | EIA Electric Power Annual Table 11.1, 2015-2025. All IEEE and any-method SAIDI, SAIFI and CAIDI columns are retained separately. SAIDI/CAIDI units are minutes; SAIFI is interruption frequency. Reporting utilities change over time. |
| `energy_co2_annual.csv` | All annual series in EIA MER Table 11.1, 1973-2025, million metric tonnes of energy-related CO2. Use the publisher's total `TETCEUS`, not an improvised sum of selected fuel components. |
| `energy_co2_per_person_annual.csv` | Published total energy CO2 x 1,000 / same-year BEA population in thousands, yielding metric tonnes/person. These are territorial energy emissions, not all greenhouse gases, lifecycle emissions or emissions embodied in imports. |
| `peer_real_gdp_annual.csv` | Six preselected countries, 1990-2025, WDI/Eurostat/OECD/IMF via OWID. Constant-2021-PPP output/person, not current PPPs, market FX, median income or welfare. Complete provider response and original-source metadata/licenses are retained. |
| `peer_life_expectancy_annual.csv` | World Bank WDI country estimates via FRED, six countries, 1960-2024. The direct comparison uses the complete shared 2011-2024 period. Country methods and release vintages still vary. |
| `peer_life_expectancy_un_annual.csv` | Provider sensitivity: UN WPP 2024 historical estimates, six countries, 1950-2023, via OWID. Source inputs exclude pre-1950 mixed historical numbers and later projections. Never append these estimates to the main WDI or NCHS series. |
| `learning_outcomes_assessments.csv` | NCES NAEP grade 4, national **all students**, reading and mathematics, seven requested assessment years 2011-2024. Separate subject scale points, not percentages correct or grade-equivalent years. No annual interpolation. |
| `learning_official_comparisons.csv` | Every official ordered comparison among 2011, 2019 and 2024 for both subjects. Differences are **focal minus target**, reconciled to the mean estimates. Published significance classifications are not our tests or causal effects. |
| `holistic_data_checks.csv` | Farm output/input/TFP identity within five-decimal publication rounding. This is internal accounting QA, not independent validation of a production model or causal technology attribution. |

### Household comparability and uncertainty

Census documents redesigned income questions for income year **2013** and a
processing update with revised observations available from **2017**. The main
income/Gini panels begin in 2017; the takeaway comparison begins in 2019. We do
not apply a fixed historical rescaling to claim a constant-method income history.
See the archived `census_income_methods.html`. Earlier histories remain in the
tables with their qualifications, not silently deleted. Survey nonresponse,
household composition and sampling uncertainty also matter. No income/Gini
significance claim is inferred from annual fluctuations or an unavailable SE.

### Physical production and energy delivery

Farm output/input/TFP indexes reconcile under the source identity and base.
Their log changes therefore admit an **accounting** split, not a causal estimate
of mechanisation, genetics, management or R&D. The indices are weighted economic
quantities, not tonnes of food. Labor input is not a farmer headcount. USDA TFP
and integrated BEA-BLS industry TFP have different definitions and are not forced
to match or spliced to make one continuous account.

IEEE reliability metrics are kept apart from EIA's any-method aggregates.
Major-event days use the IEEE rolling five-year duration threshold; non-IEEE
utilities define major events differently. The chart converts published minutes
to hours and records both columns. Excluding major events is not an all-weather
performance estimate, a causal climate classification or a renewables effect.
Utility/customer coverage changes, so this is not a fixed-panel comparison.

### International reconciliation and attribution

The six countries are the U.S., UK, Germany, France, Japan and South Korea.
They are selected benchmarks, not a representative global sample; South Korea
is an explicit catch-up comparator. Matched comparisons use the same observed
country-years and provider definition. Raw longer histories remain available.
GDP uses constant-2021-PPP volumes; no current-year exchange-rate conversion or
second CPI adjustment is applied. Indexing does not itself harmonise definitions.

The national U.S. chapter retains NCHS. The peer comparison retains WDI for every
country. `reports/life_expectancy_source_comparison.csv` shows the NCHS/WDI/UN
overlap: different provider estimates are not described as an actual jump in
life expectancy. No UN estimate or national extra year is appended to the WDI
comparison. Period estimates are not forecasts of a birth cohort's lifespan.

### Learning and causal evidence

NAEP service requests, result flags and service versions are archived. Mean
estimates and paired comparisons must reconcile and share a service version.
Missing/suppressed statistics are not zero. The public service warns that
results can be revised: these are explicitly versioned snapshots, not a claim
that a saved response is a perpetually current live estimate. Official paired
classifications are retained without fabricating standard errors or attributing
score changes to technology, pandemic policy or school resources.

`reports/causal_evidence.csv` contains the complete selected estimate-level
research dataset: randomized clinical primary endpoints and mortality contrasts,
plus explicitly curated published writing-experiment estimates. Full public
ClinicalTrials.gov protocol/results/adverse-event JSON is archived. Hazard
ratios remain hazard ratios, with their reported 95% intervals—not absolute risk
reductions or percentage-point benefits. The trials have specific populations,
industry sponsors and limited follow-up. Selected cases are not a systematic
review or a score for all medical innovation.

The Noy-Zhang numeric extract is identified as a published-result synthesis,
not our participant-level reanalysis. Its original participant essays and code
are not redistributed. The recorded feasibility review does not assert that
reuse is prohibited; original data/design/reuse prerequisites are simply not
treated as satisfied by a public link alone. No national AI effect, experience-
curve causal coefficient or refitted clinical hazard model is claimed.

### Rights and refresh integrity

Credit Census, USDA ERS, EIA, NCES/NAEP, BEA, BLS, NCHS/NCI, FRED, the original
study investigators/sponsors, World Bank and OWID as applicable. WDI metadata
retain **CC BY 4.0** attribution; the UN observations used here retain
**CC BY 3.0 IGO**. OWID metadata and processing are credited separately.
No pre-1950 Riley/JSTOR numerical series is republished in the selected life input.

USDA downloads use system `curl` with ordinary TLS verification for provider
certificate compatibility; TLS verification is never disabled. Provider
responses are byte-preserved. A refresh stages every new source and manifest
before promotion; a failed provider cannot partially replace the saved source
snapshot. Cached responses must match the archived URL/body request, and the
manifest records the request end-year so future offline verification does not
silently switch catalogues. Required history, peer coverage and assessment
coordinates are checked; a different statistic cannot be relabelled as a mean.

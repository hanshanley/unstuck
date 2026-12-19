# Research design

An evidence-led research project asking whether technological progress has
escaped stagnation, and whether its benefits are reaching society.

The [flagship synthesis](../reports/overview.md) gives quantitative takeaways,
counterevidence and inference limits, with [thematic chapters](../reports/chapters/README.md),
[international benchmarks](../reports/international.md) and
[assessed causal evidence](../reports/causal_evidence.md). The
[technical baseline](../reports/pilot.md), [figures](../publication/substack/)
and [complete replayable download](https://github.com/hanshanley/unstuck/releases/latest/download/unstuck-pilot.zip) retain the
underlying comparisons. There is no composite society-wide progress score.

## Research question

Has the pace of technological advancement changed since Peter Thiel's 2011
stagnation argument? Specifically: are technologies improving faster, in their
own units, than they did before, and is that true beyond computing?

The primary evidence is the [technology frontier panel](../reports/technology.md):
13 registered series measuring what technologies can do or what they cost at
roughly fixed quality, in computing and beyond it. The
[registry](technology.toml) fixed the series, direction, aggregation, eras and
classification rule before any rate was computed. Productivity, income, health
and learning are a second question, whether technology reaches the economy and
people, and are not treated as measures of technology.

The project will test the thesis, not assume its refutation. Thiel's argument
already recognizes progress in computing, so better computers or AI alone are
not sufficient counterevidence. His claims about energy, transport, medicine,
and economic prosperity provide more demanding tests.

We will distinguish three questions:

1. **Capability:** Can technology do more, more reliably, or at lower real cost?
2. **Deployment:** Is that capability used at meaningful scale outside the lab?
3. **Public benefit:** Are people experiencing better health, affordability,
   productivity, safety, or access?

A frontier breakthrough is not automatically a deployed improvement. A deployed
improvement is not automatically an economy-wide acceleration.

## Initial scope

- U.S. economic and societal outcomes, with global technology-frontier
  comparisons where appropriate. This is a starting scope, not a claim about
  the whole world.
- Historical framing from **1945 onward**, retaining the actual comparable
  start of every measure rather than inventing earlier values. GDP and period
  life expectancy have genuine 1945 observations; other series begin later.
  Compare the postwar and pre-2011 record, the 2010s, and the most recent observed
  period without treating short post-pandemic rebounds as a new regime.
- Use each dataset's actual latest observation. Do not extrapolate missing
  years or describe older data as current.
- Begin with productivity, energy, biotechnology, and computing. Add transport
  and the built environment before drawing conclusions about broad progress.
- Start with reproducible research and an explanatory essay or series, not a
  dashboard or a single composite progress index.

## Measurement framework

| Area | Capability or cost | Deployment | Public benefit and checks |
| --- | --- | --- | --- |
| Computing and AI | Quality-adjusted computing prices; cost per successful, fixed task | Firm adoption and actual workflow use | Measured task productivity and aggregate spillovers; distinguish demonstrations from realized gains |
| Energy | Observed generation and storage costs, with consistent assumptions | Generation shares, installed capacity, and storage use | Real retail electricity prices, reliability, and emissions; distinguish plant costs from system costs |
| Biotechnology and health | Sequencing costs; clinically demonstrated treatment improvements | Treatment uptake and patient access | Age-standardized disease-specific outcomes and treatment costs; sequencing is not a health-outcome proxy |
| Transport | Delivered passenger/freight service costs and performance | Utilization and service availability | Travel time, safety, and affordability; speed alone is insufficient |
| Built environment | Construction productivity and delivery costs | Completed housing and infrastructure | Delivery times and access; separate technology from land prices, financing, and regulation |
| Economy-wide cross-check | Labor and total factor productivity | Sectoral breadth of gains | Real median income and essential-service affordability, with distributional breakdowns where available |

Productivity and welfare measures are cross-checks, not direct estimates of the
causal contribution of technology. Capital deepening, business cycles, public
health, policy, and distribution can change these outcomes independently.

## Initial source inventory

The pilot archives complete BLS, EIA, and NHGRI source responses and normalizes
their historical observations. See [data definitions and reproduction](../data/README.md)
for units, coverage rules, and the source and processed-data manifests.

| Source | Intended use | Coverage or qualification |
| --- | --- | --- |
| [Thiel, The End of the Future (2011)](https://www.nationalreview.com/2011/10/end-future-peter-thiel) | Define the original claims and possible counterevidence | Primary argument, not a dataset |
| [BLS public API](https://www.bls.gov/developers/) | Nonfarm business output per hour and all-items CPI-U | Direct BLS index `PRS85006093` and CPI `CUUR0000SA0`; preserve annual/quarterly distinctions and revision footnotes |
| [EIA electricity data](https://www.eia.gov/electricity/data.php) | Prices, generation, capacity, and reliability | Coverage varies by table; distinguish nominal prices, real prices, capacity, and generation |
| [NHGRI DNA sequencing costs](https://www.genome.gov/about-genomics/fact-sheets/DNA-Sequencing-Costs-Data) | Historical sequencing production costs | The linked workbook covers 2001 through May 2022; excludes downstream interpretation and is not a clinical-outcome series |
| [BLS TFP via FRED](https://fred.stlouisfed.org/series/MFPNFBS) | Input-adjusted productivity, 1948 onward | Linked historical index; 1987-onward overlap validated against direct BLS `MPU4910012` |
| [NCI SEER cancer mortality](https://seer.cancer.gov/statfacts/html/all.html) | Observed age-adjusted national outcome | All races and both sexes, per 100,000, 2000 U.S. standard; modeled trends and 2026 projections kept out of observations |
| [Berkeley Lab solar costs](https://energyanalysis.lbl.gov/publications/us-utility-scale-solar-2026-edition) | PV installation costs and model-based LCOE | Complete queried source sheets; AC/DC samples distinct; 2024-2025 preliminary flags preserved |
| [BEA real GDP](https://fred.stlouisfed.org/series/GDPCA) and [population](https://fred.stlouisfed.org/series/B230RC0A052NBEA) | Same-year derived real GDP per person, including 1945 | National-accounts quantities in chained 2017 USD; no additional CPI deflation; wartime-base sensitivities included |
| [NCHS final 2024 life tables](https://www.cdc.gov/nchs/data/nvsr/nvsr75/nvsr75-05.pdf) | Period life expectancy back through 1945 | Table 19's single historical compilation; national/state geography and methods changes retained; not a birth-cohort forecast |
| [Integrated BEA-BLS industry account](https://www.bea.gov/data/special-topics/integrated-industry-level-production-account-klems) | Current sector-wide production/productivity comparisons, 1997-2024 | All 63 industries and 20 non-overlapping groups; integrated gross-output measures differ from official BLS series |
| Historical BEA-BLS research tables from that catalogue | Postwar sector context, 1947-2016 | Experimental, explicitly lower-quality 2020 vintage; not spliced to the current account |
| [Census P60 Table 2](https://www2.census.gov/programs-surveys/demo/tables/p60/289/table2.xlsx) | Median household income with its sampling error | Published 90% MOEs; 2013 and 2017 method overlaps used only to bridge breaks |
| [FDA NDA approvals summary](https://www.fda.gov/about-fda/histories-product-regulation/summary-nda-approvals-receipts-1938-present) | New molecular entities approved per year | Definition changes in 1951, 1977 and 2004; counts are output, not therapeutic value |
| [CSIS launch costs via OWID](https://ourworldindata.org/grapher/cost-space-launches-low-earth-orbit) | Cost per kg to low Earth orbit by vehicle | Per-vehicle estimates, 2021 USD; vehicles first launched through 2019 |
| [Epoch AI ML hardware](https://epoch.ai/data/machine-learning-hardware) | Accelerator peak FLOP/s per release-price dollar | CC BY 4.0; peak throughput at nominal list price |
| [World Bank PIP via OWID](https://ourworldindata.org/grapher/incomes-across-distribution-wb) | Peer median disposable income per person | 2021 PPP; same survey comparability spell only; the PIP API itself was unavailable |
| [Our World in Data technology charts](https://ourworldindata.org/technological-change) | Transistors (Rupp), fastest supercomputer (TOP500), memory and disk prices (McCallum), solar module prices and onshore wind LCOE (IRENA) | World frontier or market series; complete CSV and metadata archived for each |
| [Epoch AI notable models](https://epoch.ai/data/notable-ai-models) | Training compute of the largest notable AI model each year | CC BY 4.0; compute is an input to capability |
| [EIA Monthly Energy Review Tables 2.6 and 7.2b](https://www.eia.gov/totalenergy/data/monthly/) | Derived fossil power-plant heat rate, 1949 onward | Fuel input / net generation; EIA's own Table A6 is not downloadable as data |
| [USDA ERS feed grains yearbook](https://www.ers.usda.gov/data-products/feed-grains-database/feed-grains-yearbook-tables) | U.S. corn yield per harvested acre since 1866 | Latest marketing year flagged preliminary |
| [EPA Automotive Trends Report](https://www.epa.gov/automotive-trends) | New light-duty vehicle real-world fuel economy since 1975 | Fleet average; parsed from the report's Table 2.1 |
| [BEA real R&D investment via FRED](https://fred.stlouisfed.org/series/Y694RX1A020NBEA) | Research effort for the ideas-getting-harder comparison | Aggregate, not technology-specific |

Additional source candidates to validate before use: BLS industry productivity;
IRENA observed renewable costs; NREL cost benchmarks; broader CDC/NCHS and SEER
outcomes; representative workflow adoption; fixed-quality construction costs;
and U.S. DOT safety/journey/freight statistics. ACS commute times now require a
Census API key and remain unmeasured. Published projections, vendor claims,
and isolated technology demonstrations must remain separate from observations.

The current edition also archives Census income/Gini definitions, USDA farm
accounts, EIA reliability and energy CO2, WDI/UN peer metadata, NCES NAEP means
and official paired comparisons, and complete public randomized clinical results.
The [20-sector outcome map](../reports/sector_outcome_coverage.md) distinguishes
direct measures, selected-subsector context and still-unmeasured service quality.
Source selection does not imply that every country's data begin in 1945 or that
every current sector has a measured welfare outcome.

## Analysis rules

The [project critique and responses](critique.md) records known weaknesses.
The [question/claim map and inference methods](inference.md) operationalise the
argument without treating a descriptive comparison as causal. Machine-readable
contracts are `metrics.toml`, `claims.toml` and `sector_domain_map.csv`; the
generated [synthesis](../reports/overview.md) records the current takeaways.

- Define the metric, direction of improvement, units, deflator, geography,
  coverage, and comparison windows before selecting results for the narrative.
- Show native-unit levels and rates of improvement. Use log scales for
  multiplicative cost changes, with clearly labeled axes.
- Compare full historical trajectories and rolling five- and ten-year growth
  where coverage permits. Distinguish continued improvement from acceleration.
- Treat 1945 as a historical frame, not an estimated break or universally
  neutral baseline. Compare 1947/1950 peacetime starts where appropriate, and
  never relabel later observations as 1945 data.
- Check alternative windows, revisions, pandemic effects, changing technology
  definitions, and quality adjustments. Treat short histories as provisional.
- Do not mix global frontier costs with U.S. household prices as if they were
  directly comparable. Use separate panels and explain the delivery chain.
- Include weak or stagnant sectors; do not select only solar, AI, and genomics.
- Do not treat patents, spending, valuations, approvals, or benchmark scores as
  sufficient evidence of societal progress.
- Report missing evidence explicitly. An unavailable series is not evidence of
  stagnation, and an improved outcome is not by itself causal proof.
- Keep a sector-level evidence matrix rather than hide conflicting results in
  an arbitrarily weighted index.
- Separate within-industry growth, nominal economic size and additive growth
  contributions. Never average productivity indexes into a sector aggregate,
  double-count parent/child components, or label contributions as sector growth.

Before interpreting the pilot, specify the evidence needed for three possible
conclusions: **frontier-only progress**, **sectoral escape from stagnation**, and
**broad-based escape**. The latter requires sustained deployed gains across
multiple non-computing domains and corroborating economic or societal outcomes.
The choice of domains, duration, and thresholds must be disclosed and tested for
sensitivity rather than chosen to obtain a preferred verdict.

## Milestones and deliverables

1. **Charter and measurement design:** establish the question, scope, source
   inventory, and evidence rules. This document retains the initial charter.
2. **Validated data foundation:** acquire the productivity, EIA, and NHGRI
   histories; record source URLs, retrieval dates, units, licenses, source
   vintages, checksums, and coverage. Check duplicates, missing periods, and
   transformations. Retain complete permitted source downloads.
3. **Pilot analysis:** connect capability, deployment, and outcomes in energy
   and health; establish the computing comparison and productivity baseline.
   Document evidence gaps before expanding the scope.
4. **Breadth and robustness:** add transport and construction, test alternative
   historical windows, and assess whether gains are concentrated or widespread.
5. **Publication:** produce an evidence-led essay, a reproducible chart set,
   complete analysis-data downloads, and a limitations/methods explanation.

The initial three-figure pilot covered productivity, electricity and sequencing.
The current evidence adds the 1945 macro/health frame, observed cancer mortality,
solar costs, all 63 integrated-account industries in 20 sectors, and separate
historical sector research from 1947. Direct sector checks now include one-unit
building duration, relative airline fares and computer-investment prices.
These are not interchangeable measures. Full system costs, treatment uptake,
fixed-task computing performance, AI adoption, journey times, fixed-quality
construction costs and distributional outcomes still require evidence.

Keep raw sources, cleaned data, transformations, and figures separate. Large or
redistribution-restricted data should use an appropriate external archive and
reproducible retrieval instructions rather than be copied indiscriminately into
Git. Downloadable analysis data should contain the complete underlying rows,
not only metadata.

Commit and push verified, coherent milestones to GitHub as they are completed,
including data-validation and analysis progress. Do not publish an interim
finding as a settled verdict.

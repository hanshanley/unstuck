# Technology frontier panel

The study's primary evidence: what technologies can do, or cost at roughly fixed quality, in their own units. The stagnation argument conceded computing and claimed that progress elsewhere had slowed. So the question here is not whether anything improved but whether the *rate* of improvement changed, in computing and beyond it.

## Method, fixed in advance

The [registry](../research/technology.toml) (SHA-256 `887f330fbe74`) fixed every series, its direction, its aggregation rule, the eras and the classification rule before any rate was computed. In each era the improvement rate is the OLS slope of log value on year, signed so that improvement is positive (for prices and fuel use, a fall), in log points a year. A rate of 69 log points a year is a doubling (or halving) every year; 6.9 is every ten years. Intervals use Newey-West HAC standard errors; an era needs six observations. A change is called faster or slower only when its 95% interval excludes zero; Holm-adjusted p-values are shown across series. Values in brackets in the era table are endpoint rates for eras with too few observations for a trend.

The eras match the productivity tests in the [synthesis](overview.md): the postwar boom (1947-1973), the slowdown (1973-1995), the IT boom and aftermath (1995-2011) and the years since the essay (2011-latest).

![Computing frontier](../publication/substack/computing_frontier.png)

![Technologies beyond computing](../publication/substack/physical_frontier.png)

## Improvement rate by era

Log points a year, with 95% intervals.

| Technology | Realm | Unit | Coverage | 1947-1973 | 1973-1995 | 1995-2011 | 2011-latest |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Transistors per chip | computing | transistors | 1971-2021 | (43.2) | 33.0 [31.3, 34.8] | 39.9 [36.6, 43.2] | 32.8 [30.8, 34.8] |
| Fastest supercomputer | computing | gigaFLOP/s | 1993-2026 |  | (15.8) | 65.7 [63.4, 68.1] | 37.2 [34.3, 40.0] |
| Memory price | computing | constant 2020 USD per TB | 1957-2023 | 40.8 [22.3, 59.2] | 50.4 [43.3, 57.5] | 48.9 [40.8, 57.1] | 9.9 [6.3, 13.5] |
| Disk price | computing | constant 2020 USD per TB | 1956-2023 | 26.3 [21.8, 30.7] | 38.0 [28.2, 47.7] | 56.4 [48.6, 64.3] | 12.0 [10.0, 13.9] |
| Computer prices (BEA) | computing | chained price index, 2017=100 | 1959-2025 | 22.7 [19.7, 25.8] | 15.7 [14.4, 17.1] | 14.0 [10.8, 17.3] | 0.1 [-0.3, 0.5] |
| AI training compute | computing | FLOP | 1950-2026 | 71.9 [-2.4, 146.1] | 73.7 [53.5, 93.8] | 52.9 [18.4, 87.3] | 150.3 [132.8, 167.8] |
| Solar module price | beyond computing | constant 2025 USD per watt | 1975-2025 |  | 12.6 [9.3, 16.0] | 7.2 [4.5, 10.0] | 16.2 [12.6, 19.8] |
| Onshore wind cost | beyond computing | constant 2025 USD per kWh | 1984-2025 |  | 4.0 [1.6, 6.4] | 4.5 [3.6, 5.4] | 9.8 [8.3, 11.3] |
| Fossil plant fuel per kWh | beyond computing | Btu per kWh | 1949-2025 | 1.3 [0.7, 1.9] | 0.1 [0.1, 0.2] | 0.5 [0.4, 0.6] | 0.8 [0.7, 0.9] |
| Corn yield | beyond computing | bushels per acre | 1866-2026 | 4.1 [3.7, 4.5] | 1.6 [1.1, 2.2] | 1.6 [1.0, 2.2] | 1.5 [0.4, 2.6] |
| New-vehicle fuel economy | beyond computing | real-world miles per gallon | 1975-2025 |  | 1.9 [0.6, 3.3] | 0.6 [-0.1, 1.3] | 1.2 [1.0, 1.5] |
| Launch cost to orbit | beyond computing | constant 2021 USD per kg | 1962-2019 | 10.8 [5.7, 15.8] | 0.4 [0.3, 0.5] | 2.5 [-0.7, 5.6] | 6.4 [0.6, 12.3] |
| Genome sequencing cost | beyond computing | constant 2025 USD per genome | 2001-2022 |  |  | 98.3 [72.8, 123.8] | 29.4 [24.2, 34.7] |

## Did improvement speed up after 2011?

Primary test: since 2011 against 1995-2011.

| Technology | Reference | Since 2011 | Change [95% interval] | p | Holm p | Result | Endpoint check |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Transistors per chip | 39.9 | 32.8 | -7.1 [-11.2, -2.9] | 0.004 | 0.017 | slower | agrees |
| Fastest supercomputer | 65.7 | 37.2 | -28.6 [-32.3, -24.9] | 0.000 | 0.000 | slower | agrees |
| Memory price | 48.9 | 9.9 | -39.1 [-48.3, -29.8] | 0.000 | 0.000 | slower | agrees |
| Disk price | 56.4 | 12.0 | -44.5 [-52.8, -36.2] | 0.000 | 0.000 | slower | agrees |
| Computer prices (BEA) | 14.0 | 0.1 | -13.9 [-17.3, -10.6] | 0.000 | 0.000 | slower | agrees |
| AI training compute | 52.9 | 150.3 | +97.5 [+58.8, +136.1] | 0.000 | 0.001 | faster | agrees |
| Solar module price | 7.2 | 16.2 | +9.0 [+4.5, +13.5] | 0.001 | 0.004 | faster | agrees |
| Onshore wind cost | 4.5 | 9.8 | +5.3 [+3.5, +7.1] | 0.000 | 0.000 | faster | agrees |
| Fossil plant fuel per kWh | 0.5 | 0.8 | +0.4 [+0.2, +0.5] | 0.000 | 0.000 | faster | agrees |
| Corn yield | 1.6 | 1.5 | -0.1 [-1.3, +1.1] | 0.838 | 0.838 | no detectable change |  |
| New-vehicle fuel economy | 0.6 | 1.2 | +0.6 [-0.1, +1.4] | 0.082 | 0.247 | no detectable change |  |
| Launch cost to orbit | 2.5 | 6.4 | +3.9 [-2.9, +10.8] | 0.214 | 0.429 | no detectable change |  |
| Genome sequencing cost | 98.3 | 29.4 | -68.9 [-95.0, -42.9] | 0.000 | 0.001 | slower | agrees |

![Technology improvement rates](../publication/substack/technology_rates.png)

## Is it back to the postwar pace?

Secondary test: since 2011 against 1947-1973, only where both eras are covered.

| Technology | Reference | Since 2011 | Change [95% interval] | p | Holm p | Result | Endpoint check |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Memory price | 40.8 | 9.9 | -30.9 [-49.9, -11.8] | 0.011 | 0.043 | slower | agrees |
| Disk price | 26.3 | 12.0 | -14.3 [-19.3, -9.3] | 0.001 | 0.004 | slower | agrees |
| Computer prices (BEA) | 22.7 | 0.1 | -22.7 [-25.8, -19.6] | 0.000 | 0.000 | slower | agrees |
| AI training compute | 71.9 | 150.3 | +78.5 [+1.6, +155.3] | 0.047 | 0.140 | faster | agrees |
| Fossil plant fuel per kWh | 1.3 | 0.8 | -0.4 [-1.1, +0.2] | 0.149 | 0.297 | no detectable change |  |
| Corn yield | 4.1 | 1.5 | -2.6 [-3.7, -1.4] | 0.000 | 0.002 | slower | agrees |
| Launch cost to orbit | 10.8 | 6.4 | -4.3 [-12.3, +3.6] | 0.238 | 0.297 | no detectable change |  |

Not testable for lack of coverage in one of the two eras: Transistors per chip, Fastest supercomputer, Solar module price, Onshore wind cost, New-vehicle fuel economy, Genome sequencing cost.

## Are ideas getting harder to find?

Bloom, Jones, Van Reenen and Webb (2020) argue that steady exponential progress needs ever more research effort. The aggregate version below divides TFP growth by mean real R&D investment in each era and indexes it to the postwar boom. Aggregate R&D is not specific to any technology above, and TFP is a residual.

| Era | Years | Real R&D, mean (billion 2017 USD) | R&D vs postwar | TFP growth (% a year) | TFP growth per R&D dollar (postwar = 100) |
| --- | --- | --- | --- | --- | --- |
| Postwar boom | 1948-1973 | 80 | 1.00x | 1.86 | 100.0 |
| Slowdown | 1973-1995 | 217 | 2.72x | definition break |  |
| IT boom and aftermath | 1995-2011 | 402 | 5.04x | 1.07 | 11.4 |
| Since the essay | 2011-2025 | 658 | 8.25x | 0.84 | 5.5 |

![Research effort and productivity](../publication/substack/research_effort.png)

## What each series measures, and what it does not

- **Transistors per microprocessor** (World frontier; transistors; annual (largest chip reported that year)). Counts transistors, not performance; the largest chip each year, not typical chips.
- **Fastest supercomputer (TOP500 Rmax)** (World frontier; gigaFLOP/s; annual (number one system)). One machine's LINPACK benchmark; starts in 1993.
- **Memory (DRAM) price per terabyte** (U.S. market prices; constant 2020 USD per TB; annual (cheapest observed)). Compiled retail and list prices; quality beyond capacity is not held fixed.
- **Disk drive price per terabyte** (U.S. market prices; constant 2020 USD per TB; annual (cheapest observed)). Capacity price only; speed and reliability are not held fixed.
- **Quality-adjusted computer investment prices** (U.S.; chained price index, 2017=100; annual). Statistical-agency hedonic index; depends on quality-adjustment methods.
- **Training compute of the largest notable AI model** (World frontier; FLOP; annual_max (largest notable model published that year)). An input to AI capability, not capability itself; depends on Epoch's notability list.
- **Solar photovoltaic module price** (World; constant 2025 USD per watt; annual). Module price only; installed systems and firm delivered power cost more.
- **Onshore wind levelized cost of energy** (World (new projects); constant 2025 USD per kWh; annual). Capacity-weighted LCOE of new projects; includes financing and site quality.
- **Fossil power plant fuel per kWh (heat rate)** (U.S. electric power sector; Btu per kWh; annual (derived: fossil fuel input / fossil net generation)). Fleet average, so it reflects the mix of old and new plants and of coal versus gas.
- **Corn yield per harvested acre** (U.S.; bushels per acre; annual). Weather drives year-to-year swings; gains are close to linear in bushels, so log rates fall mechanically.
- **New light-duty vehicle fuel economy** (U.S. new fleet; real-world miles per gallon; annual). Fleet average: shifts to trucks and heavier, more powerful vehicles offset engine gains.
- **Cheapest launch cost to low Earth orbit** (World; constant 2021 USD per kg; annual (cheapest vehicle available by that year)). Per-vehicle CSIS estimates; a step series that changes only when a cheaper vehicle flies.
- **Cost of sequencing a human genome** (U.S. (NHGRI-funded centres); constant 2025 USD per genome; annual (cheapest observation), deflated by CPI-U). Production cost at large centres; ends in 2022 and starts in 2001.

## Gaps

- **Transport speed.** No open series of airliner or journey speed was found; ACS commute times now require a Census API key.
- **Batteries.** Battery cell price series on Our World in Data are licensed and not redistributable; the open Ziegler-Trancik data carry no licence.
- **Drug development.** R&D cost per approval estimates are licensed. Approvals per year are in the [health chapter](chapters/health.md).
- **Delivered performance.** Transistor counts, peak FLOP/s and training compute are inputs or peaks, not delivered capability on fixed tasks.

## Data

[All series, one row per series-year](../data/processed/technology_series.csv) · [Era rates](technology_era_rates.csv) · [Contrasts](technology_contrasts.csv) · [Research effort](research_effort.csv) · [Derived heat rate with its EIA components](../data/processed/fossil_heat_rate_annual.csv)

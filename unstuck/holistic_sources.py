"""Bounded public-source additions for household outcomes, physical production and peers."""

from urllib.parse import urlencode


def source_requests() -> list[dict]:
    result = [
        {
            "id": "census_income_methods",
            "file": "census_income_methods.html",
            "url": "https://www.census.gov/library/stories/2019/09/us-median-household-income-not-significantly-different-from-2017.html",
            "publisher": "U.S. Census Bureau",
            "title": "Income survey redesign and processing comparability",
            "format": "html",
            "expected_markers": ["2013", "2017", "processing system"],
            "rights": "Federal government methods; cite U.S. Census Bureau.",
        }
    ]
    for identifier, series, title in [
        ("fred_median_household_income", "MEHOINUSA672N", "Real median household money income"),
        ("fred_nominal_household_income", "MEHOINUSA646N", "Nominal median household money income"),
        ("fred_household_gini", "GINIALLRH", "Household money-income Gini, all races"),
    ]:
        result.append(
            {
                "id": identifier,
                "file": identifier + ".html",
                "url": f"https://fred.stlouisfed.org/data/{series}.txt",
                "publisher": "U.S. Census Bureau, distributed by FRED",
                "title": title,
                "format": "html",
                "expected_markers": [series, "Annual"],
                "rights": "Federal government statistics; cite Census and FRED.",
            }
        )
    for identifier, number, name, version in [
        (
            "usda_national_productivity",
            "5408",
            "table-1-indices-of-farm-outputs-inputs-and-total-factor-productivity-for-the-united-states-1948-2023",
            "42931",
        ),
        (
            "usda_national_inputs",
            "5409",
            "table-1a-price-indices-and-implicit-quantities-of-farm-outputs-and-inputs-for-the-united-states-1948-2023",
            "72656",
        ),
    ]:
        result.append(
            {
                "id": identifier,
                "file": identifier + ".xlsx",
                "url": f"https://www.ers.usda.gov/media/{number}/{name}.xlsx?v={version}",
                "publisher": "U.S. Department of Agriculture, Economic Research Service",
                "title": "National agricultural productivity accounts, 1948-2023, 2026 release",
                "documentation_url": "https://www.ers.usda.gov/data-products/agricultural-productivity-in-the-united-states",
                "format": "xlsx",
                "transport": "curl",
                "rights": "Federal government data; cite USDA ERS and source qualifications.",
            }
        )
    for suffix, extension in [("history", "xlsx"), ("methods", "html")]:
        result.append(
            {
                "id": "eia_reliability_" + suffix,
                "file": "eia_reliability." + extension,
                "url": "https://www.eia.gov/electricity/annual/"
                + ("xls/epa_11_01.xlsx" if extension == "xlsx" else "html/epa_11_01.html"),
                "publisher": "U.S. Energy Information Administration",
                "title": "Electric Power Annual, Table 11.1: distribution-system reliability",
                "format": "xlsx" if extension == "xlsx" else "html",
                "expected_markers": ["Reliability", "IEEE", "SAIDI"],
                "rights": "Federal government data; cite EIA and distinguish reporting methods.",
            }
        )
    for identifier, chart, column, publisher in [
        (
            "owid_peer_gdp",
            "gdp-per-capita-worldbank",
            "GDP per capita",
            "Eurostat, OECD, IMF and World Bank (2026), distributed by Our World in Data",
        ),
        (
            "owid_peer_life",
            "life-expectancy",
            "Life expectancy",
            "United Nations World Population Prospects (2024), distributed by Our World in Data",
        ),
    ]:
        for metadata in [False, True]:
            extension = "metadata.json" if metadata else "csv"
            filtered = identifier == "owid_peer_life" and not metadata
            url = f"https://ourworldindata.org/grapher/{chart}.{extension}"
            if filtered:
                url += "?tab=table&time=1950..2023&country=USA~GBR~DEU~FRA~JPN~KOR&csvType=filtered"
            result.append(
                {
                    "id": identifier
                    + ("_metadata" if metadata else "_filtered" if filtered else ""),
                    "file": identifier + "." + extension,
                    "url": url,
                    "publisher": publisher,
                    "title": column + (": provider metadata" if metadata else ""),
                    "format": "owid_metadata" if metadata else "owid_csv",
                    "value_column": column,
                    "rights": "Credit original providers and Our World in Data. OWID CC BY 4.0; "
                    "World Bank open data/UN source terms retained in provider metadata.",
                }
            )
        indicator = "1294305" if identifier == "owid_peer_gdp" else "1118466"
        result.append(
            {
                "id": identifier + "_source_metadata",
                "file": identifier + ".source_metadata.json",
                "url": f"https://api.ourworldindata.org/v1/indicators/{indicator}.metadata.json",
                "publisher": publisher,
                "title": column + ": original-source provenance and licenses",
                "format": "owid_indicator_metadata",
                "rights": "Provider metadata: original licenses and attribution retained in full.",
            }
        )
    for notes in [False, True]:
        result.append(
            {
                "id": "eia_energy_co2" + ("_notes" if notes else ""),
                "file": "eia_energy_co2_notes.xlsx" if notes else "eia_energy_co2.csv",
                "url": "https://www.eia.gov/totalenergy/data/browser/"
                + ("xls.php?tbl=T11.01&freq=a" if notes else "csv.php?tbl=T11.01"),
                "publisher": "U.S. Energy Information Administration",
                "title": "Monthly Energy Review 11.1: energy-related CO2 by source",
                "format": "xlsx" if notes else "csv",
                "rights": "Federal data; cite EIA and retain scope qualifications.",
            }
        )
    for code in ["USA", "GBR", "DEU", "FRA", "JPN", "KOR"]:
        series = "SPDYNLE00IN" + code
        result.append(
            {
                "id": "fred_peer_life_" + code,
                "file": "fred_peer_life_" + code + ".html",
                "url": f"https://fred.stlouisfed.org/data/{series}.txt",
                "publisher": "World Bank World Development Indicators, distributed by FRED",
                "title": f"Period life expectancy at birth, both sexes, {code}",
                "format": "html",
                "expected_markers": [series, "Annual"],
                "rights": "World Bank CC BY 4.0; credit World Bank, national providers and FRED.",
            }
        )
    result.append(
        {
            "id": "naep_api_methods",
            "file": "naep_api_methods.html",
            "url": "https://www.nationsreportcard.gov/api_documentation.aspx",
            "publisher": "National Center for Education Statistics",
            "title": "NAEP official data service definitions and comparison semantics",
            "format": "html",
            "expected_markers": ["GetAdhocData.aspx", "MN:MN"],
            "rights": "Federal statistical documentation; cite NCES/NAEP.",
        }
    )
    for subject, scale in [("MAT", "MRPCM"), ("RED", "RRPCM")]:
        for comparison in [False, True]:
            query = {
                "type": "sigacrossyear" if comparison else "data",
                "subject": subject,
                "grade": "4",
                "subscale": scale,
                "jurisdiction": "NT",
                "variable": "TOTAL",
                "stattype": "MN:MN",
                "Year": "2024R3,2019R3,2011R3"
                if comparison
                else "2024R3,2022R3,2019R3,2017R3,2015R3,2013R3,2011R3",
            }
            identifier = (
                "naep_grade4_comparison_" if comparison else "naep_grade4_service_"
            ) + subject
            result.append(
                {
                    "id": identifier,
                    "file": identifier + ".json",
                    "url": "https://www.nationsreportcard.gov/Dataservice/GetAdhocData.aspx?"
                    + urlencode(query),
                    "publisher": "National Center for Education Statistics, NAEP",
                    "title": f"Grade 4 national {subject}: "
                    + ("official year comparisons" if comparison else "mean scores"),
                    "format": "naep_json",
                    "query": query,
                    "rights": "Federal estimates; cite NCES and the archived query vintage.",
                }
            )
    for identifier, trial in [
        ("clinical_fourier", "NCT01764633"),
        ("clinical_dapa_hf", "NCT03036124"),
        ("clinical_evolve", "NCT00345839"),
    ]:
        result.append(
            {
                "id": identifier,
                "file": identifier + ".json",
                "url": f"https://clinicaltrials.gov/api/v2/studies/{trial}",
                "publisher": "ClinicalTrials.gov / NLM; sponsor-reported results",
                "title": f"{trial}: complete protocol, randomized results and adverse-event tables",
                "format": "clinical_trial_json",
                "trial_id": trial,
                "rights": "Credit investigators, sponsors and ClinicalTrials.gov.",
            }
        )
    return result

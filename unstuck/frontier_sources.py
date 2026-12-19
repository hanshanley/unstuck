"""Sources for the critique's open gaps: the stagnation argument's own examples."""

OWID_PIP_QUERY = (
    "indicator=median&decile=nan&period=day&survey_comparability=spells"
    "&country=USA~GBR~DEU~FRA~JPN~KOR~CAN~ITA"
)


def source_requests() -> list[dict]:
    return [
        {
            "id": "fda_nda_summary",
            "file": "fda_nda_summary.html",
            "url": "https://www.fda.gov/about-fda/histories-product-regulation/"
            "summary-nda-approvals-receipts-1938-present",
            "publisher": "U.S. Food and Drug Administration, History Office",
            "title": "Summary of NDA approvals and receipts, 1938 to the present",
            "format": "html",
            "expected_markers": ["New Molecular Entities", "Biologic License Applications"],
            "rights": "U.S. federal government work; cite FDA.",
        },
        {
            "id": "census_p60_table2",
            "file": "census_p60_table2.xlsx",
            "url": "https://www2.census.gov/programs-surveys/demo/tables/p60/289/table2.xlsx",
            "documentation_url": "https://www.census.gov/data/tables/2026/demo/income-poverty/"
            "p60-289.html",
            "publisher": "U.S. Census Bureau, Current Population Survey ASEC",
            "title": "Income in the United States: 2025, Table 2 (medians with 90% MOE)",
            "format": "xlsx",
            "rights": "U.S. federal government statistics; cite the Census Bureau.",
        },
        {
            "id": "owid_launch_cost",
            "file": "owid_launch_cost.csv",
            "url": "https://ourworldindata.org/grapher/cost-space-launches-low-earth-orbit.csv",
            "publisher": "CSIS Aerospace Security Project (2022), distributed by Our World in Data",
            "title": "Launch cost per kilogram to low Earth orbit, by vehicle",
            "format": "csv_columns",
            "required_columns": [
                "Entity",
                "Year",
                "Launch cost per kilogram of payload",
                "Launch vehicle class",
            ],
            "rights": "Credit CSIS Aerospace Security Project and Our World in Data (CC BY 4.0).",
        },
        {
            "id": "owid_launch_cost_metadata",
            "file": "owid_launch_cost.metadata.json",
            "url": "https://ourworldindata.org/grapher/cost-space-launches-low-earth-orbit"
            ".metadata.json",
            "publisher": "Our World in Data",
            "title": "Launch cost per kilogram: definitions and citation",
            "format": "owid_metadata",
            "rights": "Our World in Data metadata, CC BY 4.0.",
        },
        {
            "id": "epoch_ml_hardware",
            "file": "epoch_ml_hardware.csv",
            "url": "https://epoch.ai/data/ml_hardware.csv",
            "documentation_url": "https://epoch.ai/data/machine-learning-hardware",
            "publisher": "Epoch AI",
            "title": "Data on machine learning hardware (complete CSV)",
            "format": "csv_columns",
            "required_columns": [
                "Hardware name",
                "Release date",
                "Release price (USD)",
                "FP32 (single precision) performance (FLOP/s)",
            ],
            "rights": "Epoch AI, Creative Commons Attribution 4.0; credit Epoch AI.",
        },
        {
            "id": "epoch_ml_hardware_page",
            "file": "epoch_ml_hardware.html",
            "url": "https://epoch.ai/data/machine-learning-hardware",
            "publisher": "Epoch AI",
            "title": "Machine learning hardware: documentation and licence",
            "format": "html",
            "expected_markers": ["creativecommons.org/licenses/by/4.0"],
            "rights": "Epoch AI, CC BY 4.0.",
        },
        {
            "id": "owid_pip_median",
            "file": "owid_pip_median.csv",
            "url": "https://ourworldindata.org/grapher/incomes-across-distribution-wb.csv?"
            + OWID_PIP_QUERY
            + "&csvType=filtered",
            "publisher": "World Bank Poverty and Inequality Platform (2026), via Our World in Data",
            "title": "Median income or consumption per day, by comparability spell",
            "format": "csv_columns",
            "required_columns": ["Entity", "Code", "Year"],
            "rights": "World Bank PIP CC BY 4.0; credit the World Bank and Our World in Data.",
        },
        {
            "id": "owid_pip_median_metadata",
            "file": "owid_pip_median.metadata.json",
            "url": "https://ourworldindata.org/grapher/incomes-across-distribution-wb"
            ".metadata.json?" + OWID_PIP_QUERY,
            "publisher": "Our World in Data",
            "title": "PIP median by spell: column definitions in CSV order",
            "format": "owid_metadata",
            "rights": "Our World in Data metadata, CC BY 4.0.",
        },
    ]

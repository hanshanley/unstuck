"""Sources for the technology frontier panel: what technologies can do and cost."""

OWID = "https://ourworldindata.org/grapher/"
OWID_RIGHTS = "Credit the original producer and Our World in Data (CC BY 4.0)."


def owid(identifier: str, slug: str, publisher: str, title: str, columns: list[str]) -> list:
    return [
        {
            "id": identifier,
            "file": identifier + ".csv",
            "url": OWID + slug + ".csv",
            "publisher": publisher + ", distributed by Our World in Data",
            "title": title,
            "format": "csv_columns",
            "required_columns": ["Entity", "Code", "Year", *columns],
            "rights": OWID_RIGHTS,
        },
        {
            "id": identifier + "_metadata",
            "file": identifier + ".metadata.json",
            "url": OWID + slug + ".metadata.json",
            "publisher": "Our World in Data",
            "title": title + ": definitions and citation",
            "format": "owid_metadata",
            "rights": "Our World in Data metadata, CC BY 4.0.",
        },
    ]


def eia(identifier: str, table: str, title: str) -> dict:
    return {
        "id": identifier,
        "file": identifier + ".csv",
        "url": f"https://www.eia.gov/totalenergy/data/browser/csv.php?tbl={table}",
        "documentation_url": "https://www.eia.gov/totalenergy/data/monthly/",
        "publisher": "U.S. Energy Information Administration, Monthly Energy Review",
        "title": title,
        "format": "csv",
        "rights": "Federal government data; cite EIA.",
    }


def source_requests() -> list[dict]:
    return [
        *owid(
            "owid_transistors",
            "transistors-per-microprocessor",
            "Karl Rupp (2022), Microprocessor trend data",
            "Transistors per microprocessor",
            ["Transistors per microprocessor"],
        ),
        *owid(
            "owid_supercomputer",
            "supercomputer-power-flops",
            "TOP500 (Strohmaier et al.)",
            "Computational capacity of the fastest supercomputer",
            ["Computational capacity of the fastest supercomputer"],
        ),
        *owid(
            "owid_memory_storage",
            "historical-cost-of-computer-memory-and-storage",
            "John C. McCallum (2023) and U.S. BLS",
            "Historical price of computer memory and storage",
            ["Memory", "Disk"],
        ),
        *owid(
            "owid_solar_module",
            "solar-pv-prices",
            "IRENA (2025) and other sources",
            "Solar photovoltaic module price",
            ["Solar PV module cost"],
        ),
        *owid(
            "owid_lcoe",
            "levelized-cost-of-energy",
            "IRENA (2026)",
            "Levelized cost of energy for renewables",
            ["Onshore wind"],
        ),
        {
            "id": "epoch_ai_models",
            "file": "epoch_ai_models.csv",
            "url": "https://epoch.ai/data/notable_ai_models.csv",
            "documentation_url": "https://epoch.ai/data/notable-ai-models",
            "publisher": "Epoch AI",
            "title": "Data on notable AI models (complete CSV)",
            "format": "csv_columns",
            "required_columns": ["Model", "Publication date", "Training compute (FLOP)"],
            "rights": "Epoch AI, Creative Commons Attribution 4.0; credit Epoch AI.",
        },
        {
            "id": "epoch_ai_models_page",
            "file": "epoch_ai_models.html",
            "url": "https://epoch.ai/data/notable-ai-models",
            "publisher": "Epoch AI",
            "title": "Notable AI models: documentation and licence",
            "format": "html",
            "expected_markers": ["creativecommons.org/licenses/by/4.0"],
            "rights": "Epoch AI, CC BY 4.0.",
        },
        eia("eia_power_fuel", "T02.06", "Table 2.6 Electric power sector energy consumption"),
        eia(
            "eia_power_generation",
            "T07.02B",
            "Table 7.2b Electricity net generation: electric power sector",
        ),
        {
            "id": "usda_feed_grains",
            "file": "usda_feed_grains.xlsx",
            "url": "https://www.ers.usda.gov/media/5764/feed-grains-yearbook-tables-all-years.xlsx",
            "documentation_url": "https://www.ers.usda.gov/data-products/feed-grains-database/"
            "feed-grains-yearbook-tables",
            "publisher": "USDA Economic Research Service, Feed Grains Database",
            "title": "Feed grains yearbook tables, all years (Table 1: corn yield since 1866)",
            "format": "xlsx",
            "transport": "curl",
            "rights": "Federal government data; cite USDA ERS.",
        },
        {
            "id": "epa_automotive_trends",
            "file": "epa_automotive_trends.pdf",
            "url": "https://www.epa.gov/system/files/documents/2026-02/420r26001.pdf",
            "documentation_url": "https://www.epa.gov/automotive-trends",
            "publisher": "U.S. Environmental Protection Agency",
            "title": "The 2025 EPA Automotive Trends Report (EPA-420-R-26-001)",
            "format": "pdf",
            "rights": "Federal government work; cite EPA.",
        },
        {
            "id": "fred_real_rd",
            "file": "fred_real_rd.html",
            "url": "https://fred.stlouisfed.org/data/Y694RX1A020NBEA.txt",
            "publisher": "U.S. Bureau of Economic Analysis, distributed by FRED",
            "title": "Real gross domestic product: research and development investment",
            "format": "html",
            "expected_markers": ["Y694RX1A020NBEA", "Annual"],
            "rights": "Federal government statistics; cite BEA and FRED.",
        },
    ]

import json

import pytest

from unstuck.data import parse_bls
from unstuck.postwar_data import life_expectancy_table, postwar_energy, real_gdp_per_person


def fred_page(series, units, observations):
    rows = "".join(
        f"<tr><th>{year}-01-01</th><td>{value}</td></tr>" for year, value in observations
    )
    return (
        f'{series} {units} Annual<table id="data-table-observations">'
        f"<tr><th>DATE</th><th>VALUE</th></tr>{rows}</table>"
    )


def test_real_output_per_person_joins_same_year_and_scales_billion_vs_thousand(tmp_path):
    (tmp_path / "fred_real_gdp.html").write_text(
        fred_page(
            "GDPCA",
            "Billions of Chained 2017 Dollars",
            [(1945, 2500), (1946, 2400)],
        )
    )
    (tmp_path / "fred_bea_population.html").write_text(
        fred_page(
            "B230RC0A052NBEA",
            "Thousands",
            [(1945, 140000)],
        )
    )
    rows = real_gdp_per_person(tmp_path)
    assert rows[0]["derived_real_gdp_per_capita_chained_2017_usd"] == pytest.approx(17857.142857)
    assert rows[1]["derived_real_gdp_per_capita_chained_2017_usd"] is None


def test_1945_anchor_does_not_substitute_a_later_observation(tmp_path):
    (tmp_path / "fred_real_gdp.html").write_text(
        fred_page(
            "GDPCA",
            "Billions of Chained 2017 Dollars",
            [(1946, 2400)],
        )
    )
    (tmp_path / "fred_bea_population.html").write_text(
        fred_page(
            "B230RC0A052NBEA",
            "Thousands",
            [(1946, 142000)],
        )
    )
    with pytest.raises(ValueError, match="1945 macroeconomic anchor"):
        real_gdp_per_person(tmp_path)


def test_postwar_energy_preserves_pre_series_gaps_and_correct_per_person_units():
    rows = postwar_energy(
        [{"year": 1949, "series_id": "ELETPUS", "generation_gwh": 500}],
        [{"year": 1960, "real_cents_per_kwh": 20, "real_base_year": 2025}],
        [{"year": year, "population_thousands": 1000} for year in [1945, 1949, 1960]],
    )
    by_year = {row["year"]: row for row in rows}
    assert by_year[1945]["generation_kwh_per_person"] is None
    assert by_year[1945]["real_residential_price_cents_per_kwh"] is None
    assert by_year[1949]["generation_kwh_per_person"] == 500
    assert by_year[1960]["real_residential_price_cents_per_kwh"] == 20


def life_page(rows):
    return (
        "Table 19. Estimated life expectancy at birth\nAll races and origins\n"
        "Both\nArea and year       sexes    Male   Female\n" + rows
    )


def test_life_history_uses_both_sexes_and_preserves_flags_and_provenance():
    rows = life_expectancy_table(
        [(51, life_page("1946. . . 66.7 64.4 69.4\n1945**. . . 65.9 63.6 67.9\n"))],
        report_year=1946,
    )
    assert rows[0]["period_life_expectancy_at_birth_years"] == 65.9
    assert rows[0]["source_year_flags"] == "**"
    assert rows[0]["source_pdf_page"] == 51


def test_life_history_rejects_an_unobserved_1945_gap():
    with pytest.raises(ValueError, match="missing required years"):
        life_expectancy_table([(51, life_page("1946. . . 66.7 64.4 69.4\n"))], report_year=1946)


def test_missing_national_life_cells_are_not_replaced_by_later_subgroup_values():
    text = life_page(
        "1946. . . 66.7 64.4 69.4\n1945**. . . \u2026 \u2026 \u2026 --- 71.9 68.1 75.6\n"
    )
    with pytest.raises(ValueError, match="missing required years"):
        life_expectancy_table([(51, text)], report_year=1946)


def test_cpi_annual_value_and_missing_month_qualification_are_preserved(tmp_path):
    records = [
        {
            "year": "2025",
            "period": f"M{month:02}",
            "value": "100" if month != 10 else "-",
            "footnotes": []
            if month != 10
            else [{"text": "Data unavailable due to lapse in appropriations"}],
        }
        for month in range(1, 13)
    ]
    records.append({"year": "2025", "period": "M13", "value": "999", "footnotes": []})
    payload = {"Results": {"series": [{"seriesID": "CUUR0000SA0", "data": records}]}}
    (tmp_path / "bls.json").write_text(json.dumps(payload))
    _, _, cpi = parse_bls(tmp_path, [{"id": "bls_cpi_test", "file": "bls.json"}])
    assert cpi[0]["index_1982_84_100"] == 999
    assert cpi[0]["available_monthly_observations"] == 11
    assert cpi[0]["unavailable_months"] == "10"
    assert "lapse in appropriations" in cpi[0]["monthly_coverage_notes"]

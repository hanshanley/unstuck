import pytest

from unstuck.sector_data import (
    aggregate_sectors,
    check_labor_productivity,
    sector_for_code,
    source_number,
    year_header,
)


def sector_inputs():
    industries = [
        {
            "industry_code": code,
            "sector_code": "31-33",
            "year": 2024,
            "nominal_value_added_millions": size,
            "share_of_account_nominal_value_added_pct": size,
            "tfp_index": index,
        }
        for code, size, index in [("333", 80, 50), ("334", 20, 150)]
    ]
    contributions = [
        {"industry_code": code, "year": 2024, "component": component, "value": value}
        for code, capital, labor, tfp in [("333", 0.1, 0.2, 0.3), ("334", 0.05, 0.15, 0.2)]
        for component, value in [
            ("Capital", capital),
            ("Labor", labor),
            ("Integrated TFP Growth", tfp),
            ("Value Added", capital + labor + tfp),
        ]
    ]
    return industries, contributions


def test_sector_contributions_are_added_not_weighted_or_averaged_indexes():
    industries, contributions = sector_inputs()
    row = aggregate_sectors(industries, contributions)[0]
    assert row["integrated_tfp_growth_contribution_pp"] == pytest.approx(0.5)
    assert row["value_added_contribution_pp"] == pytest.approx(1.0)
    assert row["share_of_account_nominal_value_added_pct"] == 100
    assert "tfp_index" not in row


def test_sector_missing_member_is_not_treated_as_zero_or_renormalized():
    industries, contributions = sector_inputs()
    contributions = [
        row
        for row in contributions
        if not (row["industry_code"] == "334" and row["component"] == "Integrated TFP Growth")
    ]
    industries[1]["share_of_account_nominal_value_added_pct"] = None
    row = aggregate_sectors(industries, contributions)[0]
    assert row["integrated_tfp_growth_contribution_pp"] is None
    assert row["share_of_account_nominal_value_added_pct"] is None


def test_sector_duplicate_industries_cannot_be_double_counted():
    industries, contributions = sector_inputs()
    with pytest.raises(ValueError, match="Duplicate observation"):
        aggregate_sectors([*industries, industries[0]], contributions)


def test_industry_productivity_concept_is_gross_output_per_hour():
    check_labor_productivity(200, 100, 200)
    with pytest.raises(ValueError, match="gross output per hour"):
        check_labor_productivity(200, 100, 150)


def test_sector_header_is_discovered_after_empty_provider_rows():
    rows = [
        ("A title",),
        (None,),
        ("Industry Description", "component", *[str(year) for year in range(1998, 2025)]),
    ]
    index, columns = year_header(rows, component=True)
    assert index == 2
    assert columns[0] == (2, 1998)
    assert columns[-1] == (28, 2024)


def test_unknown_industries_and_unavailable_source_values_are_not_reclassified():
    with pytest.raises(ValueError, match="Unmapped"):
        sector_for_code("ZZ")
    assert source_number("N.A.") is None
    assert source_number(0) == 0

import pytest

from unstuck.analysis import annualized_growth


def test_compound_growth_uses_elapsed_years_not_number_of_rows():
    assert annualized_growth({2020: 100, 2021: 110, 2022: 121}, 2020, 2022) == pytest.approx(10)


def test_growth_does_not_bridge_unobserved_years():
    assert annualized_growth({2020: 100, 2022: 121}, 2020, 2022) is None


@pytest.mark.parametrize(
    "values,start,end", [({2020: 100}, 2020, 2020), ({2020: 0, 2021: 10}, 2020, 2021)]
)
def test_invalid_growth_windows_are_rejected(values, start, end):
    with pytest.raises(ValueError):
        annualized_growth(values, start, end)

import math

import pytest

from unstuck.breadth import contribution_concentration
from unstuck.inference import changes, compare_rates
from unstuck.synthesis import validate_claim_direction

SPEC = {"id": "test", "change": "log", "direction": 1, "unit": "index", "breaks": []}


def levels(rates):
    result = {1997: 100.0}
    for year, rate in enumerate(rates, start=1998):
        result[year] = result[year - 1] * math.exp(rate / 100)
    return result


def test_constant_growth_does_not_invent_stochastic_precision():
    result = compare_rates(levels([2] * 28), SPEC, 1997, 2011, 2025, minimum=8, lags=2)
    assert result["difference"] == pytest.approx(0, abs=1e-10)
    assert result["ci95_low"] is None
    assert result["status"] == "no_residual_variation_descriptive_only"


def test_short_recent_regime_has_effect_size_but_no_confidence_interval():
    result = compare_rates(levels([2] * 8 + [3] * 6), SPEC, 1997, 2005, 2011, minimum=8, lags=2)
    assert result["difference"] == pytest.approx(1)
    assert result["p_value"] is None
    assert result["status"] == "short_regime_descriptive_only"


def test_hac_contrast_estimates_known_rate_change_with_serial_variation():
    noise = [0.2 * math.sin(i / 2) for i in range(14)]
    rates = [2 + value for value in noise] + [2.5 + value for value in noise]
    result = compare_rates(levels(rates), SPEC, 1997, 2011, 2025, minimum=8, lags=2)
    assert result["difference"] == pytest.approx(0.5)
    assert result["ci95_low"] < 0.5 < result["ci95_high"]
    assert result["status"] == "approximate_HAC_interval"


def test_temporary_level_shock_does_not_become_a_persistent_rate_change():
    values = levels([2] * 28)
    values[2015] *= 1.2
    result = compare_rates(values, SPEC, 1997, 2011, 2025, minimum=8, lags=2)
    assert result["difference"] == pytest.approx(0, abs=1e-10)
    assert result["ci95_low"] <= 0 <= result["ci95_high"]


def test_rate_comparisons_refuse_missing_years_and_definition_breaks():
    values = levels([2] * 28)
    assert changes(values, 1997, 2011, {**SPEC, "breaks": [2005]}) is None
    del values[2004]
    assert changes(values, 1997, 2011, SPEC) is None


def test_life_expectancy_like_changes_stay_in_native_units():
    spec = {**SPEC, "change": "difference"}
    assert changes({2000: 70, 2001: 70.2, 2002: 70.4}, 2000, 2002, spec) == pytest.approx(
        [0.2, 0.2]
    )


def test_concentration_distinguishes_positive_gains_from_negative_offsets():
    result = contribution_concentration([0.4, 0.3, 0.2, 0.1, -0.5])
    assert result["top_three_share_of_positive_pct"] == pytest.approx(90)
    assert result["top_three_share_of_net_pct"] == pytest.approx(180)
    assert result["negative_offsets_pp"] == pytest.approx(-0.5)


def test_nonpositive_net_does_not_produce_a_misleading_net_share():
    assert contribution_concentration([0.2, -0.3])["top_three_share_of_net_pct"] is None


def test_reviewed_claim_cannot_silently_keep_a_reversed_direction():
    claim = {"id": "cost", "require_negative": ["cost_change"]}
    validate_claim_direction(claim, {"cost_change": -2})
    with pytest.raises(ValueError, match="Review stale claim"):
        validate_claim_direction(claim, {"cost_change": 2})

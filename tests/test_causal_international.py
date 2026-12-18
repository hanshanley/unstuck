from copy import deepcopy

import pytest

from unstuck.causal_analysis import registered_effect
from unstuck.international import PEER_ORDER, common_history
from unstuck.sources import validate_download


def clinical_fixture():
    return {
        "protocolSection": {
            "designModule": {
                "designInfo": {"allocation": "RANDOMIZED"},
                "enrollmentInfo": {"count": 100},
            },
            "sponsorCollaboratorsModule": {"leadSponsor": {"name": "Test sponsor"}},
            "identificationModule": {"nctId": "NCT00000000"},
        },
        "resultsSection": {
            "outcomeMeasuresModule": {
                "outcomeMeasures": [
                    {
                        "type": "PRIMARY",
                        "title": "Defined clinical endpoint",
                        "timeFrame": "Two years",
                        "analyses": [
                            {
                                "paramType": "Hazard Ratio (HR)",
                                "paramValue": "0.8",
                                "ciPctValue": "95",
                                "ciLowerLimit": "0.7",
                                "ciUpperLimit": "0.9",
                            }
                        ],
                    }
                ]
            }
        },
    }


def clinical_spec():
    return {
        "id": "test",
        "population": "Defined trial population",
        "treatment": "Intervention",
        "control": "Placebo",
        "source_id": "test_trial",
        "doi": "test",
        "limitation": "No national extrapolation",
        "reviewed_primary_ci": "below_one",
    }


def test_trial_effect_stays_a_hazard_ratio_not_a_risk_difference():
    result = registered_effect(clinical_fixture(), clinical_spec(), 0, "primary")
    assert result["estimate"] == 0.8 and result["metric"] == "hazard ratio vs placebo"
    assert (result["ci95_low"], result["ci95_high"]) == (0.7, 0.9)


@pytest.mark.parametrize(
    "change,match",
    [
        ("nonrandom", "randomized design"),
        ("wrong_interval", "non-95%"),
        ("wrong_metric", "do not relabel"),
        ("reversed_interpretation", "interpretation"),
    ],
)
def test_reviewed_causal_labels_reject_incompatible_inputs(change, match):
    payload = deepcopy(clinical_fixture())
    analysis = payload["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"][0]["analyses"][
        0
    ]
    if change == "nonrandom":
        payload["protocolSection"]["designModule"]["designInfo"]["allocation"] = "NON_RANDOMIZED"
    elif change == "wrong_interval":
        analysis["ciPctValue"] = "90"
    elif change == "wrong_metric":
        analysis["paramType"] = "Risk Ratio"
    else:
        analysis["ciUpperLimit"] = "1.2"
    with pytest.raises(ValueError, match=match):
        registered_effect(payload, clinical_spec(), 0, "primary")


def test_peer_comparison_does_not_compress_a_missing_interior_year():
    rows = [
        {"country_code": code, "year": str(year), "value": "100"}
        for code in PEER_ORDER
        for year in range(2011, 2026)
        if not (code == "FRA" and year == 2019)
    ]
    with pytest.raises(ValueError, match="complete shared annual history"):
        common_history(rows)


def test_naep_wrong_statistic_is_not_relabelled_a_mean():
    import json

    source = {
        "id": "naep",
        "format": "naep_json",
        "query": {
            "subject": "MAT",
            "subscale": "MRPCM",
            "stattype": "MN:MN",
            "type": "data",
            "Year": "2024R3",
        },
    }
    row = {
        "subject": "MAT",
        "grade": 4,
        "jurisdiction": "NT",
        "variable": "TOTAL",
        "scale": "MRPCM",
        "stattype": "RP:RP",
        "year": 2024,
    }
    with pytest.raises(ValueError, match="population/query mismatch"):
        validate_download(source, json.dumps({"status": 200, "result": [row]}).encode())

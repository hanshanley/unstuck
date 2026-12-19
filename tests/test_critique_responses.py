"""Regression tests for the safeguards added in response to research/critique.md."""

import json
import math
import zipfile

import pytest

from unstuck import release
from unstuck.crosscheck import compare_csv, compare_values
from unstuck.inference import compare_eras, era_rates
from unstuck.robustness import endpoint_change
from unstuck.synthesis import overall_conclusion

LOG = {"id": "lp", "change": "log", "direction": 1, "unit": "index", "breaks": []}


def growth(rates_by_year: dict[int, float], start: int = 1947) -> dict:
    values = {start: 100.0}
    for year in range(start + 1, max(rates_by_year) + 1):
        values[year] = values[year - 1] * math.exp(rates_by_year.get(year, 0) / 100)
    return values


def test_era_contrast_detects_a_known_slowdown_against_the_postwar_era():
    wobble = {year: 0.3 * math.sin(year) for year in range(1948, 2026)}
    rates = {year: (3 if year <= 1973 else 1) + wobble[year] for year in wobble}
    eras = era_rates(growth(rates), LOG, 2025, minimum=8, lags=2)
    result = compare_eras(eras, "Postwar boom", "Since the essay", "postwar_pace")
    assert result["recent_minus_reference"] == pytest.approx(-2, abs=0.2)
    assert result["ci95_high"] < 0


def test_era_contrast_refuses_to_bridge_a_registered_break():
    spec = {**LOG, "breaks": [1987]}
    eras = era_rates(growth({year: 1 for year in range(1948, 2026)}), spec, 2025, minimum=8, lags=2)
    slowdown = next(row for row in eras if row["era"] == "Slowdown")
    assert slowdown["mean_rate"] is None
    assert compare_eras(eras, "Slowdown", "Since the essay", "x")["status"] == "unavailable"


def test_baseline_change_across_a_definition_break_is_not_computed():
    spec = {**LOG, "breaks": [2013]}
    result = endpoint_change({2011: 100, 2025: 120}, spec, 2011, 2025)
    assert result["direction"] == "not_like_for_like" and result["change"] is None


def test_lower_is_better_measures_report_improvement_when_they_fall():
    spec = {**LOG, "direction": -1}
    result = endpoint_change({2011: 100, 2025: 80}, spec, 2011, 2025)
    assert result["direction"] == "improved" and result["change"] == pytest.approx(-20)


def conclusion_inputs(*, mixed=True, postwar_high=-0.1, computing_faster=("AI compute",)):
    def row(metric, direction):
        return {
            "metric": metric,
            "role": "outcome",
            "direction_from_reference": direction,
            "baseline_robustness": "same direction from every comparable baseline",
        }

    ledger = [row("Mortality", "improved"), row("Learning", "worsened" if mixed else "improved")]
    facts = {
        "lp_postwar_diff": -1.1,
        "tfp_postwar_diff": -1.0,
        "lp_postwar_high": postwar_high,
        "tfp_postwar_high": -0.1,
        "lp_postwar_adj_p": 0.07,
        "tfp_postwar_adj_p": 0.07,
        "tech_tested": 5,
        "tech_faster": 1 + len(computing_faster),
        "tech_slower": 2,
        "tech_same": 1,
        "rd_recent_ratio": 8.2,
        "rp_recent": 5.0,
    }
    tally = {
        "computing": {"slower": ["Transistors", "Memory price"], "faster": list(computing_faster)},
        "beyond computing": {"faster": ["Solar price"], "no detectable change": ["Corn yield"]},
    }
    summary = {
        "robustness": {"ledger": ledger},
        "technology": {"tally": {"primary": tally}},
    }
    return summary, facts


def test_conclusion_is_generated_from_results_when_its_premises_hold():
    text = overall_conclusion(*conclusion_inputs())
    assert "mortality" in text and "learning" in text and "1.1" in text
    assert "improvement slowed for transistors and memory price" in text
    assert "solar price improved faster, corn yield kept their pace" in text


@pytest.mark.parametrize(
    "change",
    [
        {"mixed": False},
        {"postwar_high": 0.2},
        {"computing_faster": ("AI compute", "Transistors", "Disk price")},
    ],
)
def test_conclusion_refuses_to_publish_when_a_premise_reverses(change):
    with pytest.raises(ValueError, match="Review the overall conclusion"):
        overall_conclusion(*conclusion_inputs(**change))


def release_fixture(tmp_path, monkeypatch):
    member = tmp_path / "member.txt"
    member.write_text("data")
    downloads = tmp_path / "downloads"
    downloads.mkdir()
    monkeypatch.setattr(release, "verify_charts", lambda root: None)
    monkeypatch.setattr(release, "bundle_paths", lambda root: [member])
    manifest = {
        "file": "unstuck-pilot.zip",
        "sha256": "unused",
        "code_sha256": release.sha256(release.ROOT / "unstuck" / "release.py"),
        "files": [{"path": "member.txt", "sha256": release.sha256(member)}],
    }
    (downloads / "manifest.json").write_text(json.dumps(manifest))
    return member, downloads


def test_checkout_without_archive_still_verifies_every_member(tmp_path, monkeypatch):
    member, _ = release_fixture(tmp_path, monkeypatch)
    assert release.verify_bundle(tmp_path)["archive_verified"] is False
    with pytest.raises(ValueError, match="Missing"):
        release.verify_bundle(tmp_path, require_archive=True)
    member.write_text("tampered")
    with pytest.raises(ValueError, match="manifest is stale"):
        release.verify_bundle(tmp_path)


def test_present_archive_must_match_its_recorded_checksum(tmp_path, monkeypatch):
    _, downloads = release_fixture(tmp_path, monkeypatch)
    with zipfile.ZipFile(downloads / "unstuck-pilot.zip", "w") as archive:
        archive.writestr("member.txt", "data")
    with pytest.raises(ValueError, match="checksum mismatch"):
        release.verify_bundle(tmp_path)


def test_crosscheck_tolerates_only_floating_point_noise_in_results():
    worst = []
    assert compare_csv("a,b\n1.0000000000000002,x\n", "a,b\n1.0,x\n", "t.csv", worst) == []
    assert compare_csv("a,b\n1.001,x\n", "a,b\n1.0,x\n", "t.csv", worst)
    assert compare_csv("a,b\n1,x\n", "a,b\n1,y\n", "t.csv", worst)
    assert compare_values({"v": [0.3]}, {"v": [0.1 + 0.2]}, "j", worst) == []
    assert compare_values({"v": "improved"}, {"v": "worsened"}, "j", worst)

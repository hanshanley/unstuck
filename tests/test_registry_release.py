import json

import pytest

from unstuck.data import write_csv
from unstuck.registry import load_contract
from unstuck.release import bundle_paths
from unstuck.sector_data import SECTORS


def contract_fixture(root, panel_keys, kind="accounting decomposition"):
    (root / "research").mkdir()
    (root / "research/metrics.toml").write_text(
        "minimum_regime_observations=8\nhac_lags=2\n[[metrics]]\n"
        'id="tfp"\nlabel="TFP"\ntable="panel"\nfield="value"\nunit="index"\n'
        'change="log"\ndirection=1\nrole="accounting"\n'
        + ('panel_keys=["industry"]\n' if panel_keys else "")
    )
    (root / "research/claims.toml").write_text(
        '[[claims]]\nid="growth"\nsection="reach"\nmetrics=["tfp"]\nlimitation="scope"\n'
        'counterevidence="measurement"\nchanges_view="more evidence"\nkind="' + kind + '"\n'
    )
    (root / "research/technology.toml").write_text('[[series]]\nid="chips"\n')
    write_csv(root / "research/sector_domain_map.csv", [{"sector_code": code} for code in SECTORS])
    write_csv(
        root / "data/processed/panel.csv",
        [
            {"year": 2024, "industry": "a", "value": 100},
            {"year": 2024, "industry": "b", "value": 110},
        ],
    )


def test_registry_requires_panel_keys_before_accepting_multiple_industries(tmp_path):
    contract_fixture(tmp_path, panel_keys=False)
    with pytest.raises(ValueError, match="Duplicate observation"):
        load_contract(tmp_path)


def test_registry_preserves_distinct_industries_in_the_same_year(tmp_path):
    contract_fixture(tmp_path, panel_keys=True)
    assert load_contract(tmp_path)[0]["metrics"][0]["panel_keys"] == ["industry"]
    write_csv(
        tmp_path / "data/processed/panel.csv",
        [
            {"year": 2024, "industry": "a", "value": 100},
            {"year": 2024, "industry": "a", "value": 110},
        ],
    )
    with pytest.raises(ValueError, match="Duplicate observation"):
        load_contract(tmp_path)


def test_bundle_inventory_contains_nested_code_and_research_contracts(tmp_path):
    nested = tmp_path / "unstuck/causal/study.py"
    nested.parent.mkdir(parents=True)
    nested.write_text('"""A reproducible study."""\n')
    config = tmp_path / "research/metrics.toml"
    config.parent.mkdir()
    config.write_text("version=1\n")
    for folder in ["data/raw", "data/processed", "reports", "publication"]:
        path = tmp_path / folder / "manifest.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"sources": [], "files": []}))
    paths = bundle_paths(tmp_path)
    assert nested in paths and config in paths


def test_headline_claims_cannot_be_labelled_causal(tmp_path):
    contract_fixture(tmp_path, panel_keys=True, kind="causal estimate")
    with pytest.raises(ValueError, match="headline kind"):
        load_contract(tmp_path)

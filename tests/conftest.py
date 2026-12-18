"""A missed source mock must not turn an offline test into a live-source request."""

import subprocess
import urllib.request
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def block_unmocked_source_network(monkeypatch):
    def blocked_url(*args, **kwargs):
        raise AssertionError("Live HTTP is disabled in offline tests; mock the source response")

    original_run = subprocess.run

    def checked_run(args, *positional, **kwargs):
        if isinstance(args, (list, tuple)) and args and Path(str(args[0])).name == "curl":
            raise AssertionError("Live curl is disabled in offline tests; mock the transport")
        return original_run(args, *positional, **kwargs)

    monkeypatch.setattr(urllib.request, "urlopen", blocked_url)
    monkeypatch.setattr(subprocess, "run", checked_run)

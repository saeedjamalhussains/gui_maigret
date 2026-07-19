import importlib.util

import pytest


@pytest.mark.skipif(importlib.util.find_spec("PyQt6") is None, reason="PyQt6 is not installed")
@pytest.mark.skipif(importlib.util.find_spec("maigret") is None, reason="maigret is not installed")
def test_project_imports():
    from maigret_gui.export import normalize_rows
    from maigret_gui.worker import parse_csv_values

    assert parse_csv_values("coding, social") == ["coding", "social"]
    assert normalize_rows([]) == []

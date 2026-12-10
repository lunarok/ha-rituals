"""Fixtures for Home Assistant tests."""

import sys
from pathlib import Path

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

OUR_CUSTOM_COMPONENTS = str(Path(__file__).parents[2] / "custom_components")


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable custom integrations, ours included.

    The plugin ships its own ``custom_components`` package; add ours to it.
    """
    package = sys.modules.get("custom_components")
    if package is not None and OUR_CUSTOM_COMPONENTS not in package.__path__:
        package.__path__.append(OUR_CUSTOM_COMPONENTS)

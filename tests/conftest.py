from pathlib import Path
from typing import Any

import pytest

from scripts.common import ROOT, load_config


@pytest.fixture(scope="session")
def config_path() -> Path:
    return ROOT / "configs" / "pipeline.yaml"


@pytest.fixture(scope="session")
def cfg(config_path: Path) -> dict[str, Any]:
    return load_config(config_path)
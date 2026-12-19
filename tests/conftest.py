import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples" / "synthetic_multisite"))


@pytest.fixture(scope="session")
def demo_data(tmp_path_factory):
    import generate_data
    out = tmp_path_factory.mktemp("raw")
    generate_data.main(["--out", str(out)])
    return out


@pytest.fixture
def rng():
    return np.random.default_rng(0)

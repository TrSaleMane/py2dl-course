import shutil
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "sample_repo"
for p in (REPO, REPO / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: ノートブックを実行するテスト（check_all.py --fast で飛ばす）")


@pytest.fixture
def sample_repo(tmp_path):
    """fixtures/sample_repo の写し。テストの中で壊してよい。"""
    dst = tmp_path / "repo"
    shutil.copytree(FIXTURE, dst)
    return dst


@pytest.fixture
def lessons_env(monkeypatch):
    monkeypatch.setenv("PY2DL_LESSONS", str(FIXTURE / "lessons"))
    import checker.core

    checker.core._cache.clear()
    yield
    checker.core._cache.clear()

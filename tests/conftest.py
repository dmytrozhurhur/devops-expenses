"""Підготовка тестів: тимчасова база та щойно навчена модель."""

import os
import tempfile
from pathlib import Path

# Змінні треба задати до імпорту застосунку, щоб не чіпати справжню базу
_tmp = Path(tempfile.mkdtemp())
os.environ["DATABASE_URL"] = f"sqlite:///{(_tmp / 'test.db').as_posix()}"
os.environ["MODEL_DIR"] = str(_tmp / "model")

import pytest
from fastapi.testclient import TestClient

from app.main import app
from ml.train import train


@pytest.fixture(scope="session")
def metrics():
    return train(os.environ["MODEL_DIR"])


@pytest.fixture(scope="session")
def client(metrics):
    with TestClient(app) as test_client:
        yield test_client

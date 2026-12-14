from collections.abc import Generator

from fastapi.testclient import TestClient
import pytest

from src.main import app


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Provide a FastAPI TestClient for backend route tests."""
    with TestClient(app) as test_client:
        yield test_client

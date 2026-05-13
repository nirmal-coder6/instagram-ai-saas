"""Pytest configuration for local testing."""
import pytest
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture
def mock_env():
    """Mock environment variables for testing."""
    import os
    os.environ["DATABASE_URL"] = "postgresql://postgres:postgres@localhost:5432/instagram_ai_test"
    os.environ["REDIS_URL"] = "redis://localhost:6379/1"
    os.environ["OPENCODE_ZEN_API_KEY"] = "test_key"
    os.environ["WEBHOOK_VERIFY_TOKEN"] = "test_verify_token"
    return os.environ
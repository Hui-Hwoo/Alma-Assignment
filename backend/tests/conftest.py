import os
import sys
import types
from unittest.mock import MagicMock, patch
from uuid import uuid4

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec

os.environ.update(
    {
        "SUPABASE_URL": "https://test.supabase.co",
        "SUPABASE_SERVICE_ROLE_KEY": "test-service-role-key",
        "RESEND_API_KEY": "re_test_key",
        "ATTORNEY_NOTIFICATION_EMAIL": "attorney@test.com",
        "FRONTEND_URL": "http://localhost:3000",
        "CORS_ORIGINS": "http://localhost:3000",
        "RATE_LIMIT_ENABLED": "false",
    }
)

# Generate a test ES256 key pair
_private_key = ec.generate_private_key(ec.SECP256R1())
_public_key = _private_key.public_key()

TEST_PRIVATE_KEY = _private_key
TEST_PUBLIC_KEY = _public_key

mock_supabase = MagicMock()

_fake_module = types.ModuleType("app.core.supabase_client")
_fake_module.supabase = mock_supabase
_fake_module.Client = MagicMock()
sys.modules["app.core.supabase_client"] = _fake_module

# Mock the JWKS client before importing the app
mock_jwks_client = MagicMock()
_mock_signing_key = MagicMock()
_mock_signing_key.key = TEST_PUBLIC_KEY
mock_jwks_client.get_signing_key_from_jwt.return_value = _mock_signing_key

with patch("jwt.PyJWKClient", return_value=mock_jwks_client):
    from app.main import app  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

ATTORNEY_ID = str(uuid4())
PROSPECT_EMAIL = "jane@example.com"
SAMPLE_LEAD_ID = str(uuid4())

SAMPLE_LEAD_ROW = {
    "id": SAMPLE_LEAD_ID,
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane@example.com",
    "resume_storage_path": f"{SAMPLE_LEAD_ID}/resume.pdf",
    "resume_original_filename": "jane-resume.pdf",
    "resume_content_type": "application/pdf",
    "resume_size_bytes": 1024,
    "status": "PENDING",
    "reached_out_at": None,
    "reached_out_by": None,
    "created_at": "2026-07-08T12:00:00+00:00",
    "updated_at": "2026-07-08T12:00:00+00:00",
}


def _encode_token(payload: dict) -> str:
    return jwt.encode(payload, TEST_PRIVATE_KEY, algorithm="ES256")


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def mock_sb():
    mock_supabase.reset_mock()
    return mock_supabase


@pytest.fixture
def auth_headers():
    token = _encode_token({"sub": ATTORNEY_ID, "aud": "authenticated"})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def prospect_headers():
    token = _encode_token({"sub": str(uuid4()), "email": PROSPECT_EMAIL, "aud": "authenticated"})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def mock_attorney_profile(mock_sb):
    profile_result = MagicMock()
    profile_result.data = [{"role": "ATTORNEY"}]
    mock_sb.table.return_value.select.return_value.eq.return_value.execute.return_value = profile_result
    return mock_sb

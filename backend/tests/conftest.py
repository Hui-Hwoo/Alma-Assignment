import os
import sys
import types
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

os.environ.update({
    "SUPABASE_URL": "https://test.supabase.co",
    "SUPABASE_SERVICE_ROLE_KEY": "test-service-role-key",
    "SUPABASE_JWT_SECRET": "test-jwt-secret",
    "RESEND_API_KEY": "re_test_key",
    "ATTORNEY_NOTIFICATION_EMAIL": "attorney@test.com",
    "FRONTEND_URL": "http://localhost:3000",
    "CORS_ORIGINS": "http://localhost:3000",
})

mock_supabase = MagicMock()

_fake_module = types.ModuleType("app.core.supabase_client")
_fake_module.supabase = mock_supabase
_fake_module.Client = MagicMock()
sys.modules["app.core.supabase_client"] = _fake_module

from app.main import app  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

ATTORNEY_ID = str(uuid4())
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


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def mock_sb():
    mock_supabase.reset_mock()
    return mock_supabase


@pytest.fixture
def auth_headers():
    from jose import jwt
    token = jwt.encode(
        {"sub": ATTORNEY_ID, "aud": "authenticated"},
        "test-jwt-secret",
        algorithm="HS256",
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def mock_attorney_profile(mock_sb):
    profile_result = MagicMock()
    profile_result.data = {"role": "ATTORNEY"}
    mock_sb.table.return_value.select.return_value.eq.return_value.single.return_value.execute.return_value = profile_result
    return mock_sb

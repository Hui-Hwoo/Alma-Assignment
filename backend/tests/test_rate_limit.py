from unittest.mock import patch

from tests.conftest import SAMPLE_LEAD_ROW


def _form_data():
    return {"first_name": "Jane", "last_name": "Doe", "email": "jane@example.com"}


def _make_resume():
    from io import BytesIO

    return ("resume", ("resume.pdf", BytesIO(b"x" * 1024), "application/pdf"))


class TestRateLimit:
    @patch("app.api.leads.email_service")
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_rate_limit_blocks_after_threshold(self, mock_lead_svc, mock_storage, mock_email, client):
        mock_lead_svc.get_leads_by_email.return_value = []
        mock_storage.upload_resume.return_value = "path/to/resume.pdf"
        mock_lead_svc.create_lead.return_value = SAMPLE_LEAD_ROW

        from app.core.rate_limit import limiter

        limiter.enabled = True
        try:
            limiter.reset()

            for _ in range(5):
                response = client.post("/api/leads", data=_form_data(), files=[_make_resume()])
                assert response.status_code == 201

            response = client.post("/api/leads", data=_form_data(), files=[_make_resume()])
            assert response.status_code == 429
        finally:
            limiter.enabled = False

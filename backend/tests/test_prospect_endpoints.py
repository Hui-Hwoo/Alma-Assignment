from io import BytesIO
from unittest.mock import patch

from tests.conftest import PROSPECT_EMAIL, SAMPLE_LEAD_ID, SAMPLE_LEAD_ROW


class TestGetMyLeads:
    @patch("app.api.leads.lead_service")
    def test_success(self, mock_lead_svc, client, prospect_headers):
        mock_lead_svc.get_leads_by_email.return_value = [SAMPLE_LEAD_ROW]

        response = client.get("/api/leads/my", headers=prospect_headers)

        assert response.status_code == 200
        assert len(response.json()["items"]) == 1
        mock_lead_svc.get_leads_by_email.assert_called_once_with(PROSPECT_EMAIL)

    @patch("app.api.leads.lead_service")
    def test_empty(self, mock_lead_svc, client, prospect_headers):
        mock_lead_svc.get_leads_by_email.return_value = []

        response = client.get("/api/leads/my", headers=prospect_headers)

        assert response.status_code == 200
        assert response.json()["items"] == []

    def test_no_auth(self, client):
        response = client.get("/api/leads/my")
        assert response.status_code == 403


class TestGetMyResumeUrl:
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_success(self, mock_lead_svc, mock_storage, client, prospect_headers):
        mock_lead_svc.get_lead.return_value = SAMPLE_LEAD_ROW
        mock_storage.generate_signed_url.return_value = "https://storage.example.com/signed-resume.pdf"

        response = client.get(f"/api/leads/my/{SAMPLE_LEAD_ID}/resume-url", headers=prospect_headers)

        assert response.status_code == 200
        assert response.json()["url"] == "https://storage.example.com/signed-resume.pdf"

    @patch("app.api.leads.lead_service")
    def test_not_found(self, mock_lead_svc, client, prospect_headers):
        mock_lead_svc.get_lead.return_value = None

        response = client.get(f"/api/leads/my/{SAMPLE_LEAD_ID}/resume-url", headers=prospect_headers)

        assert response.status_code == 404

    @patch("app.api.leads.lead_service")
    def test_wrong_owner(self, mock_lead_svc, client, prospect_headers):
        other_lead = {**SAMPLE_LEAD_ROW, "email": "other@example.com"}
        mock_lead_svc.get_lead.return_value = other_lead

        response = client.get(f"/api/leads/my/{SAMPLE_LEAD_ID}/resume-url", headers=prospect_headers)

        assert response.status_code == 403

    def test_no_auth(self, client):
        response = client.get(f"/api/leads/my/{SAMPLE_LEAD_ID}/resume-url")
        assert response.status_code == 403


class TestUpdateLead:
    @patch("app.api.leads.lead_service")
    def test_success(self, mock_lead_svc, client, prospect_headers):
        mock_lead_svc.get_lead.return_value = SAMPLE_LEAD_ROW
        mock_lead_svc.update_lead.return_value = {**SAMPLE_LEAD_ROW, "first_name": "Updated"}

        response = client.put(
            f"/api/leads/{SAMPLE_LEAD_ID}",
            data={"first_name": "Updated", "last_name": "Doe", "email": PROSPECT_EMAIL},
            files=[("resume", ("resume.pdf", BytesIO(b"x" * 100), "application/pdf"))],
            headers=prospect_headers,
        )

        assert response.status_code == 200
        assert response.json()["first_name"] == "Updated"

    @patch("app.api.leads.lead_service")
    def test_not_found(self, mock_lead_svc, client, prospect_headers):
        mock_lead_svc.get_lead.return_value = None

        response = client.put(
            f"/api/leads/{SAMPLE_LEAD_ID}",
            data={"first_name": "A", "last_name": "B", "email": PROSPECT_EMAIL},
            headers=prospect_headers,
        )

        assert response.status_code == 404

    @patch("app.api.leads.lead_service")
    def test_wrong_owner(self, mock_lead_svc, client, prospect_headers):
        other_lead = {**SAMPLE_LEAD_ROW, "email": "other@example.com"}
        mock_lead_svc.get_lead.return_value = other_lead

        response = client.put(
            f"/api/leads/{SAMPLE_LEAD_ID}",
            data={"first_name": "A", "last_name": "B", "email": PROSPECT_EMAIL},
            headers=prospect_headers,
        )

        assert response.status_code == 403

    def test_no_auth(self, client):
        response = client.put(
            f"/api/leads/{SAMPLE_LEAD_ID}",
            data={"first_name": "A", "last_name": "B", "email": "a@b.com"},
        )
        assert response.status_code == 403

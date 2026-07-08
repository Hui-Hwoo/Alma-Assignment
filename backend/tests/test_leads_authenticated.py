from unittest.mock import MagicMock, patch

from tests.conftest import ATTORNEY_ID, SAMPLE_LEAD_ID, SAMPLE_LEAD_ROW


class TestListLeads:
    @patch("app.api.leads.lead_service")
    def test_success(self, mock_lead_svc, client, auth_headers, mock_attorney_profile):
        mock_lead_svc.get_leads.return_value = [SAMPLE_LEAD_ROW]

        response = client.get("/api/leads", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["first_name"] == "Jane"

    @patch("app.api.leads.lead_service")
    def test_empty_list(self, mock_lead_svc, client, auth_headers, mock_attorney_profile):
        mock_lead_svc.get_leads.return_value = []

        response = client.get("/api/leads", headers=auth_headers)

        assert response.status_code == 200
        assert response.json()["items"] == []

    def test_no_auth(self, client):
        response = client.get("/api/leads")
        assert response.status_code == 403

    def test_invalid_token(self, client, mock_sb):
        response = client.get("/api/leads", headers={"Authorization": "Bearer bad-token"})
        assert response.status_code == 401


class TestGetLead:
    @patch("app.api.leads.lead_service")
    def test_success(self, mock_lead_svc, client, auth_headers, mock_attorney_profile):
        mock_lead_svc.get_lead.return_value = SAMPLE_LEAD_ROW

        response = client.get(f"/api/leads/{SAMPLE_LEAD_ID}", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == SAMPLE_LEAD_ID
        assert data["email"] == "jane@example.com"

    @patch("app.api.leads.lead_service")
    def test_not_found(self, mock_lead_svc, client, auth_headers, mock_attorney_profile):
        mock_lead_svc.get_lead.return_value = None

        response = client.get(f"/api/leads/{SAMPLE_LEAD_ID}", headers=auth_headers)

        assert response.status_code == 404


class TestGetResumeUrl:
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_success(self, mock_lead_svc, mock_storage, client, auth_headers, mock_attorney_profile):
        mock_lead_svc.get_lead.return_value = SAMPLE_LEAD_ROW
        mock_storage.generate_signed_url.return_value = "https://signed-url.example.com"

        response = client.get(f"/api/leads/{SAMPLE_LEAD_ID}/resume-url", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["url"] == "https://signed-url.example.com"
        assert data["expires_in"] == 120

    @patch("app.api.leads.lead_service")
    def test_not_found(self, mock_lead_svc, client, auth_headers, mock_attorney_profile):
        mock_lead_svc.get_lead.return_value = None

        response = client.get(f"/api/leads/{SAMPLE_LEAD_ID}/resume-url", headers=auth_headers)

        assert response.status_code == 404


class TestUpdateLeadStatus:
    @patch("app.api.leads.lead_service")
    def test_success(self, mock_lead_svc, client, auth_headers, mock_attorney_profile):
        mock_lead_svc.get_lead.return_value = SAMPLE_LEAD_ROW
        mock_lead_svc.update_lead_status.return_value = {
            "id": SAMPLE_LEAD_ID,
            "status": "REACHED_OUT",
            "reached_out_at": "2026-07-08T12:30:00+00:00",
            "reached_out_by": ATTORNEY_ID,
        }

        response = client.patch(
            f"/api/leads/{SAMPLE_LEAD_ID}/status",
            json={"status": "REACHED_OUT"},
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "REACHED_OUT"
        assert data["reached_out_by"] == ATTORNEY_ID

    @patch("app.api.leads.lead_service")
    def test_already_reached_out(self, mock_lead_svc, client, auth_headers, mock_attorney_profile):
        mock_lead_svc.get_lead.return_value = {**SAMPLE_LEAD_ROW, "status": "REACHED_OUT"}

        response = client.patch(
            f"/api/leads/{SAMPLE_LEAD_ID}/status",
            json={"status": "REACHED_OUT"},
            headers=auth_headers,
        )

        assert response.status_code == 400

    @patch("app.api.leads.lead_service")
    def test_invalid_status_value(self, mock_lead_svc, client, auth_headers, mock_attorney_profile):
        response = client.patch(
            f"/api/leads/{SAMPLE_LEAD_ID}/status",
            json={"status": "INVALID"},
            headers=auth_headers,
        )

        assert response.status_code == 422

    @patch("app.api.leads.lead_service")
    def test_lead_not_found(self, mock_lead_svc, client, auth_headers, mock_attorney_profile):
        mock_lead_svc.get_lead.return_value = None

        response = client.patch(
            f"/api/leads/{SAMPLE_LEAD_ID}/status",
            json={"status": "REACHED_OUT"},
            headers=auth_headers,
        )

        assert response.status_code == 404

    def test_no_auth(self, client):
        response = client.patch(
            f"/api/leads/{SAMPLE_LEAD_ID}/status",
            json={"status": "REACHED_OUT"},
        )
        assert response.status_code == 403

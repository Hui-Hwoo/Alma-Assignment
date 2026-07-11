from io import BytesIO
from unittest.mock import patch

from tests.conftest import SAMPLE_LEAD_ROW


def _make_resume(filename="resume.pdf", content_type="application/pdf", size=1024):
    return ("resume", (filename, BytesIO(b"x" * size), content_type))


def _form_data():
    return {"first_name": "Jane", "last_name": "Doe", "email": "jane@example.com"}


class TestCreateLead:
    @patch("app.api.leads.email_service")
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_success(self, mock_lead_svc, mock_storage, mock_email, client):
        mock_lead_svc.get_leads_by_email.return_value = []
        mock_storage.upload_resume.return_value = "path/to/resume.pdf"
        mock_lead_svc.create_lead.return_value = SAMPLE_LEAD_ROW

        response = client.post(
            "/api/leads",
            data=_form_data(),
            files=[_make_resume()],
        )

        assert response.status_code == 201
        data = response.json()
        assert data["first_name"] == "Jane"
        assert data["last_name"] == "Doe"
        assert data["email"] == "jane@example.com"
        assert data["status"] == "PENDING"
        assert "id" in data
        assert "created_at" in data

        mock_storage.upload_resume.assert_called_once()
        mock_lead_svc.create_lead.assert_called_once()

    @patch("app.api.leads.email_service")
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_duplicate_email_updates_existing(self, mock_lead_svc, mock_storage, mock_email, client):
        mock_lead_svc.get_leads_by_email.return_value = [SAMPLE_LEAD_ROW]
        mock_storage.upload_resume.return_value = "new/path/resume.pdf"
        updated_row = {**SAMPLE_LEAD_ROW, "first_name": "Janet"}
        mock_lead_svc.update_lead.return_value = updated_row

        response = client.post(
            "/api/leads",
            data={**_form_data(), "first_name": "Janet"},
            files=[_make_resume()],
        )

        assert response.status_code == 201
        assert response.json()["first_name"] == "Janet"
        mock_lead_svc.create_lead.assert_not_called()
        mock_lead_svc.update_lead.assert_called_once()
        mock_storage.delete_resume.assert_called_once_with(SAMPLE_LEAD_ROW["resume_storage_path"])

    @patch("app.api.leads.email_service")
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_empty_first_name(self, mock_lead_svc, mock_storage, mock_email, client):
        response = client.post(
            "/api/leads",
            data={**_form_data(), "first_name": "  "},
            files=[_make_resume()],
        )
        assert response.status_code == 422

    @patch("app.api.leads.email_service")
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_empty_last_name(self, mock_lead_svc, mock_storage, mock_email, client):
        response = client.post(
            "/api/leads",
            data={**_form_data(), "last_name": ""},
            files=[_make_resume()],
        )
        assert response.status_code == 422

    @patch("app.api.leads.email_service")
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_invalid_email(self, mock_lead_svc, mock_storage, mock_email, client):
        response = client.post(
            "/api/leads",
            data={**_form_data(), "email": "notanemail"},
            files=[_make_resume()],
        )
        assert response.status_code == 422

    @patch("app.api.leads.email_service")
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_invalid_extension(self, mock_lead_svc, mock_storage, mock_email, client):
        response = client.post(
            "/api/leads",
            data=_form_data(),
            files=[_make_resume(filename="resume.txt", content_type="text/plain")],
        )
        assert response.status_code == 422

    @patch("app.api.leads.email_service")
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_invalid_content_type(self, mock_lead_svc, mock_storage, mock_email, client):
        response = client.post(
            "/api/leads",
            data=_form_data(),
            files=[_make_resume(filename="resume.pdf", content_type="text/plain")],
        )
        assert response.status_code == 422

    @patch("app.api.leads.email_service")
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_file_too_large(self, mock_lead_svc, mock_storage, mock_email, client):
        response = client.post(
            "/api/leads",
            data=_form_data(),
            files=[_make_resume(size=6 * 1024 * 1024)],
        )
        assert response.status_code == 413

    @patch("app.api.leads.email_service")
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_db_failure_cleans_up_storage(self, mock_lead_svc, mock_storage, mock_email, client):
        mock_lead_svc.get_leads_by_email.return_value = []
        mock_storage.upload_resume.return_value = "path/to/resume.pdf"
        mock_lead_svc.create_lead.side_effect = Exception("DB error")

        response = client.post(
            "/api/leads",
            data=_form_data(),
            files=[_make_resume()],
        )

        assert response.status_code == 500
        mock_storage.delete_resume.assert_called_once_with("path/to/resume.pdf")

    @patch("app.api.leads.email_service")
    @patch("app.api.leads.storage")
    @patch("app.api.leads.lead_service")
    def test_docx_upload(self, mock_lead_svc, mock_storage, mock_email, client):
        mock_lead_svc.get_leads_by_email.return_value = []
        mock_storage.upload_resume.return_value = "path/to/resume.docx"
        mock_lead_svc.create_lead.return_value = SAMPLE_LEAD_ROW

        response = client.post(
            "/api/leads",
            data=_form_data(),
            files=[
                _make_resume(
                    filename="resume.docx",
                    content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            ],
        )
        assert response.status_code == 201

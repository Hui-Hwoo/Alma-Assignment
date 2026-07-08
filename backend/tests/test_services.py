from unittest.mock import MagicMock, patch

from app.services.email import send_attorney_notification, send_prospect_confirmation


class TestEmailService:
    @patch("app.services.email.resend")
    def test_send_prospect_confirmation(self, mock_resend):
        send_prospect_confirmation("jane@example.com", "Jane")

        mock_resend.Emails.send.assert_called_once()
        call_args = mock_resend.Emails.send.call_args[0][0]
        assert call_args["to"] == ["jane@example.com"]
        assert "received" in call_args["subject"].lower()

    @patch("app.services.email.resend")
    def test_send_prospect_confirmation_handles_error(self, mock_resend):
        mock_resend.Emails.send.side_effect = Exception("API error")
        send_prospect_confirmation("jane@example.com", "Jane")

    @patch("app.services.email.resend")
    def test_send_attorney_notification(self, mock_resend):
        send_attorney_notification("Jane", "Doe", "jane@example.com")

        mock_resend.Emails.send.assert_called_once()
        call_args = mock_resend.Emails.send.call_args[0][0]
        assert "attorney@test.com" in call_args["to"]
        assert "Jane Doe" in call_args["subject"]

    @patch("app.services.email.resend")
    def test_send_attorney_notification_handles_error(self, mock_resend):
        mock_resend.Emails.send.side_effect = Exception("API error")
        send_attorney_notification("Jane", "Doe", "jane@example.com")


class TestStorageService:
    def test_upload_resume(self, mock_sb):
        from app.services.storage import upload_resume

        path = upload_resume("lead-123", b"file-content", ".pdf")

        assert path.startswith("lead-123/")
        assert path.endswith(".pdf")
        mock_sb.storage.from_.return_value.upload.assert_called_once()

    def test_generate_signed_url(self, mock_sb):
        from app.services.storage import generate_signed_url

        mock_sb.storage.from_.return_value.create_signed_url.return_value = {
            "signedURL": "https://signed.example.com"
        }

        url = generate_signed_url("path/to/file.pdf", 120)

        assert url == "https://signed.example.com"

    def test_delete_resume_success(self, mock_sb):
        from app.services.storage import delete_resume

        delete_resume("path/to/file.pdf")

        mock_sb.storage.from_.return_value.remove.assert_called_once_with(["path/to/file.pdf"])

    def test_delete_resume_handles_error(self, mock_sb):
        from app.services.storage import delete_resume

        mock_sb.storage.from_.return_value.remove.side_effect = Exception("Storage error")
        delete_resume("path/to/file.pdf")

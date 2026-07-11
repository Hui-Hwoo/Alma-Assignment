from unittest.mock import patch
from uuid import uuid4

SAMPLE_EMAIL_ROW = {
    "id": str(uuid4()),
    "name": "Joe Chance",
    "email": "joe@example.com",
    "created_at": "2026-07-08T12:00:00+00:00",
}


class TestListNotificationEmails:
    @patch("app.api.notification_emails.service")
    def test_success(self, mock_svc, client, auth_headers, mock_attorney_profile):
        mock_svc.list_all.return_value = [SAMPLE_EMAIL_ROW]

        response = client.get("/api/notification-emails", headers=auth_headers)

        assert response.status_code == 200
        assert len(response.json()["items"]) == 1
        assert response.json()["items"][0]["name"] == "Joe Chance"

    def test_no_auth(self, client):
        response = client.get("/api/notification-emails")
        assert response.status_code == 403


class TestCreateNotificationEmail:
    @patch("app.api.notification_emails.service")
    def test_success(self, mock_svc, client, auth_headers, mock_attorney_profile):
        mock_svc.create.return_value = SAMPLE_EMAIL_ROW

        response = client.post(
            "/api/notification-emails",
            json={"name": "Joe Chance", "email": "joe@example.com"},
            headers=auth_headers,
        )

        assert response.status_code == 201
        assert response.json()["email"] == "joe@example.com"

    @patch("app.api.notification_emails.service")
    def test_invalid_email(self, mock_svc, client, auth_headers, mock_attorney_profile):
        response = client.post(
            "/api/notification-emails",
            json={"name": "Joe", "email": "not-an-email"},
            headers=auth_headers,
        )

        assert response.status_code == 422


class TestUpdateNotificationEmail:
    @patch("app.api.notification_emails.service")
    def test_success(self, mock_svc, client, auth_headers, mock_attorney_profile):
        updated = {**SAMPLE_EMAIL_ROW, "name": "Jane Chance"}
        mock_svc.update.return_value = updated

        response = client.patch(
            f"/api/notification-emails/{SAMPLE_EMAIL_ROW['id']}",
            json={"name": "Jane Chance"},
            headers=auth_headers,
        )

        assert response.status_code == 200
        assert response.json()["name"] == "Jane Chance"

    @patch("app.api.notification_emails.service")
    def test_not_found(self, mock_svc, client, auth_headers, mock_attorney_profile):
        mock_svc.update.return_value = None

        response = client.patch(
            f"/api/notification-emails/{uuid4()}",
            json={"name": "Nobody"},
            headers=auth_headers,
        )

        assert response.status_code == 404


class TestDeleteNotificationEmail:
    @patch("app.api.notification_emails.service")
    def test_success(self, mock_svc, client, auth_headers, mock_attorney_profile):
        mock_svc.delete.return_value = True

        response = client.delete(
            f"/api/notification-emails/{SAMPLE_EMAIL_ROW['id']}",
            headers=auth_headers,
        )

        assert response.status_code == 204

    @patch("app.api.notification_emails.service")
    def test_not_found(self, mock_svc, client, auth_headers, mock_attorney_profile):
        mock_svc.delete.return_value = False

        response = client.delete(
            f"/api/notification-emails/{uuid4()}",
            headers=auth_headers,
        )

        assert response.status_code == 404

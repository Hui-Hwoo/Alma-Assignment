from unittest.mock import MagicMock, patch

from cryptography.hazmat.primitives.asymmetric import ec

from tests.conftest import ATTORNEY_ID, _encode_token


class TestAuthDependency:
    def test_no_authorization_header(self, client):
        response = client.get("/api/leads")
        assert response.status_code == 403

    def test_malformed_token(self, client):
        response = client.get("/api/leads", headers={"Authorization": "Bearer not.a.jwt"})
        assert response.status_code == 401

    def test_wrong_key(self, client):
        import jwt
        wrong_key = ec.generate_private_key(ec.SECP256R1())
        token = jwt.encode(
            {"sub": ATTORNEY_ID, "aud": "authenticated"},
            wrong_key,
            algorithm="ES256",
        )
        response = client.get("/api/leads", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 401

    def test_wrong_audience(self, client, mock_sb):
        token = _encode_token({"sub": ATTORNEY_ID, "aud": "wrong-audience"})
        response = client.get("/api/leads", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 401

    def test_missing_sub_claim(self, client, mock_sb):
        token = _encode_token({"aud": "authenticated"})
        response = client.get("/api/leads", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 401

    @patch("app.api.leads.lead_service")
    def test_non_attorney_role(self, mock_lead_svc, client, mock_sb):
        token = _encode_token({"sub": ATTORNEY_ID, "aud": "authenticated"})
        profile_result = MagicMock()
        profile_result.data = {"role": "USER"}
        mock_sb.table.return_value.select.return_value.eq.return_value.single.return_value.execute.return_value = profile_result

        response = client.get("/api/leads", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 403

    @patch("app.api.leads.lead_service")
    def test_no_profile_found(self, mock_lead_svc, client, mock_sb):
        token = _encode_token({"sub": ATTORNEY_ID, "aud": "authenticated"})
        profile_result = MagicMock()
        profile_result.data = None
        mock_sb.table.return_value.select.return_value.eq.return_value.single.return_value.execute.return_value = profile_result

        response = client.get("/api/leads", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 403

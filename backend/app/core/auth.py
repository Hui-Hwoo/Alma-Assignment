import jwt
from jwt import PyJWKClient
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import settings
from app.core.supabase_client import supabase

bearer_scheme = HTTPBearer()

_jwks_client = PyJWKClient(settings.jwks_url)


async def get_current_attorney(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    token = credentials.credentials

    try:
        signing_key = _jwks_client.get_signing_key_from_jwt(token)
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256", "RS256"],
            audience="authenticated",
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    user_id: str | None = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing subject claim",
        )

    result = (
        supabase.table("alma_profiles")
        .select("role")
        .eq("id", user_id)
        .execute()
    )

    if not result.data or result.data[0].get("role") != "ATTORNEY":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Attorney access required",
        )

    return {"user_id": user_id, "role": result.data[0]["role"]}


async def get_current_prospect(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    """Verify JWT for prospect users. No attorney role check."""
    token = credentials.credentials

    try:
        signing_key = _jwks_client.get_signing_key_from_jwt(token)
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256", "RS256"],
            audience="authenticated",
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    user_email: str | None = payload.get("email")
    user_id: str | None = payload.get("sub")
    if not user_email or not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing required claims",
        )

    return {"user_id": user_id, "email": user_email}

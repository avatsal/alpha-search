import time
import httpx
from fastapi import Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.config import settings

security = HTTPBearer(auto_error=False)

# token -> (email, expiry)
_cache: dict[str, tuple[str, float]] = {}
_TTL = 300  # 5 minutes


async def verify_token(
    credentials: HTTPAuthorizationCredentials = Security(security),
) -> str | None:
    if not settings.require_auth:
        return None

    if credentials is None:
        raise HTTPException(status_code=401, detail="Authorization header required")

    token = credentials.credentials
    now = time.time()

    if token in _cache:
        email, expiry = _cache[token]
        if now < expiry:
            return email
        del _cache[token]

    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(
                "https://www.googleapis.com/oauth2/v3/userinfo",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5.0,
            )
        except httpx.RequestError:
            raise HTTPException(status_code=401, detail="Token verification failed")

    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    email = resp.json().get("email", "")

    if not settings.is_email_allowed(email):
        raise HTTPException(status_code=403, detail="Access restricted to authorised users")

    _cache[token] = (email, now + _TTL)
    return email

from fastapi import Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ApiKey, User
from app.security import decode_access_token, hash_api_key

bearer = HTTPBearer(auto_error=False)

def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)) -> User:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    try:
        user_id = decode_access_token(credentials.credentials)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def project_api_key(x_api_key: str | None = Header(default=None), db: Session = Depends(get_db)) -> ApiKey:
    if not x_api_key:
        raise HTTPException(status_code=401, detail="X-API-Key header required")
    key = db.query(ApiKey).filter(ApiKey.key_hash == hash_api_key(x_api_key), ApiKey.revoked_at.is_(None)).first()
    if key is None:
        raise HTTPException(status_code=401, detail="Invalid or revoked API key")
    return key

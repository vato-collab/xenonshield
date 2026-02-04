from datetime import datetime, timedelta
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..models.user import User
from ..schemas.auth import LoginRequest, TokenPair, RefreshRequest, Token
from ..schemas.password_reset import PasswordResetRequest, PasswordResetConfirm
from ..core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_refresh_token,
    revoke_refresh_token,
    password_policy_ok,
    hash_password,
)
from ..core.config import settings
from ..services.audit import log_audit
from ..api.metrics import AUTH_COUNTER
from ..models.password_reset import PasswordResetToken
from ..models.refresh_token import RefreshToken

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenPair)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == payload.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if user.locked_until and user.locked_until > datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account locked. Try again later.")

    if not verify_password(payload.password, user.hashed_password):
        user.failed_attempts = (user.failed_attempts or 0) + 1
        if user.failed_attempts >= settings.lockout_threshold:
            user.locked_until = datetime.utcnow() + timedelta(minutes=settings.lockout_minutes)
            user.failed_attempts = 0
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    user.failed_attempts = 0
    user.locked_until = None
    db.commit()

    token = create_access_token(subject=user.username, role=user.role)
    refresh_token = create_refresh_token(db, user)
    log_audit(db, actor=user.username, action="login")
    AUTH_COUNTER.labels(action="login").inc()
    return TokenPair(access_token=token, refresh_token=refresh_token, role=user.role)


@router.post("/refresh", response_model=Token)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    user = verify_refresh_token(db, payload.refresh_token)
    token = create_access_token(subject=user.username, role=user.role)
    log_audit(db, actor=user.username, action="token_refresh")
    AUTH_COUNTER.labels(action="refresh").inc()
    return Token(access_token=token, role=user.role)


@router.post("/logout")
def logout(payload: RefreshRequest, db: Session = Depends(get_db)):
    revoke_refresh_token(db, payload.refresh_token)
    AUTH_COUNTER.labels(action="logout").inc()
    return {"status": "revoked"}


@router.post("/request-reset")
def request_reset(payload: PasswordResetRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == payload.username).first()
    if not user:
        return {"status": "ok"}  # avoid account enumeration

    token = str(uuid.uuid4())
    expires_at = datetime.utcnow() + timedelta(minutes=30)
    db.add(PasswordResetToken(user_id=user.id, token=token, expires_at=expires_at, used=False))
    db.commit()
    log_audit(db, actor=user.username, action="password_reset_requested")
    AUTH_COUNTER.labels(action="password_reset_requested").inc()

    # Demo-only: return token directly instead of email
    return {"status": "ok", "reset_token": token, "expires_at": expires_at.isoformat()}


@router.post("/reset")
def reset_password(payload: PasswordResetConfirm, db: Session = Depends(get_db)):
    record = (
        db.query(PasswordResetToken)
        .filter(PasswordResetToken.token == payload.token, PasswordResetToken.used.is_(False))
        .first()
    )
    if not record or record.expires_at < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    ok, reason = password_policy_ok(payload.new_password)
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=reason)

    user = db.query(User).filter(User.id == record.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User not found")

    user.hashed_password = hash_password(payload.new_password)
    user.failed_attempts = 0
    user.locked_until = None
    record.used = True
    db.query(RefreshToken).filter(RefreshToken.user_id == user.id).update({RefreshToken.revoked: True})
    db.commit()
    log_audit(db, actor=user.username, action="password_reset_completed")
    AUTH_COUNTER.labels(action="password_reset_completed").inc()
    return {"status": "ok"}


@router.get("/status")
def auth_status(username: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return {"status": "unknown"}
    locked = bool(user.locked_until and user.locked_until > datetime.utcnow())
    return {"status": "ok", "locked": locked, "locked_until": user.locked_until}

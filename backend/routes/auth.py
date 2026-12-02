from datetime import datetime, timezone

import requests
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.database import get_db
from ..core.email import generate_token, send_password_reset_email, send_verification_email
from ..core.logging import get_logger
from ..core.rate_limit import auth_rate_limiter
from ..core.security import (
    create_access_token,
    create_refresh_token,
    get_current_user,
    get_password_hash,
    verify_password,
    verify_token,
)
from ..models.token import PasswordResetToken, VerificationToken
from ..models.user import User
from ..schemas.user import (
    ForgotPasswordRequest,
    GoogleOAuthCallback,
    MessageResponse,
    PasswordReset,
    RefreshTokenRequest,
    TokenResponse,
    UserCreate,
    UserLogin,
    UserResponse,
)

logger = get_logger(__name__)
router = APIRouter(tags=["auth"])


def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


@router.post(
    "/register",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(auth_rate_limiter)],
)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new student account and send verification email."""
    db_user = (
        db.query(User)
        .filter((User.username == user_data.username) | (User.email == user_data.email))
        .first()
    )
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already registered",
        )

    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=hashed_password,
        role="student",
        is_verified=False,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    verification_token_str = generate_token()
    verification_token = VerificationToken(user_id=db_user.id, token=verification_token_str)
    db.add(verification_token)
    db.commit()

    send_verification_email(
        email=db_user.email,
        username=db_user.username,
        token=verification_token_str,
    )

    return MessageResponse(
        message=f"Registration successful! Please check your email ({db_user.email}) to verify your account.",
        success=True,
    )


@router.post("/verify-email", response_model=TokenResponse)
async def verify_email(token: str = Query(...), db: Session = Depends(get_db)):
    """Verify user email with verification token and return session tokens."""
    verification_token = (
        db.query(VerificationToken).filter(VerificationToken.token == token).first()
    )
    if not verification_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification token",
        )
    if not verification_token.is_valid():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification token has expired. Please register again.",
        )

    user = db.query(User).filter(User.id == verification_token.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    verification_token.is_used = True
    user.is_verified = True
    user.updated_at = _utcnow()
    db.commit()
    db.refresh(user)

    access_token = create_access_token(data={"sub": user.username})
    refresh_token = create_refresh_token(data={"sub": user.username})

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.post("/login", response_model=TokenResponse, dependencies=[Depends(auth_rate_limiter)])
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Login user with username or email and password."""
    db_user = (
        db.query(User)
        .filter(
            (User.username == user_data.username_or_email)
            | (User.email == user_data.username_or_email)
        )
        .first()
    )

    if not db_user or not verify_password(user_data.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username, email, or password",
        )

    if not db_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled",
        )

    if not db_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email before logging in. Check your inbox for the verification link.",
        )

    db_user.last_login = _utcnow()
    db.commit()
    db.refresh(db_user)

    access_token = create_access_token(data={"sub": db_user.username})
    refresh_token = create_refresh_token(data={"sub": db_user.username})

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=UserResponse.model_validate(db_user),
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_tokens(payload: RefreshTokenRequest, db: Session = Depends(get_db)):
    """Refresh access and refresh tokens using a valid refresh token in JSON body."""
    token_data = verify_token(payload.refresh_token, token_type="refresh")
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    db_user = db.query(User).filter(User.username == token_data.sub).first()
    if not db_user or not db_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    access_token = create_access_token(data={"sub": db_user.username})
    new_refresh_token = create_refresh_token(data={"sub": db_user.username})

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        user=UserResponse.model_validate(db_user),
    )


@router.post("/logout", response_model=MessageResponse)
def logout():
    """Logout user (client discards tokens)."""
    return MessageResponse(message="Logged out successfully", success=True)


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    dependencies=[Depends(auth_rate_limiter)],
)
async def forgot_password(request: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """Request a password reset email."""
    user = db.query(User).filter(User.email == request.email).first()
    if user and user.is_active:
        reset_token = generate_token()
        password_reset = PasswordResetToken(user_id=user.id, token=reset_token)
        db.add(password_reset)
        db.commit()

        send_password_reset_email(
            email=user.email,
            username=user.username,
            token=reset_token,
        )

    return MessageResponse(
        message="If an account exists with this email, you will receive password reset instructions",
        success=True,
    )


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    dependencies=[Depends(auth_rate_limiter)],
)
def reset_password(payload: PasswordReset, db: Session = Depends(get_db)):
    """Reset password using reset token and validated new password."""
    password_reset = (
        db.query(PasswordResetToken)
        .filter(PasswordResetToken.token == payload.token)
        .first()
    )
    if not password_reset:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid password reset token",
        )
    if not password_reset.is_valid():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password reset token has expired. Please request a new one.",
        )

    user = db.query(User).filter(User.id == password_reset.user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found or account is disabled",
        )

    password_reset.is_used = True
    user.hashed_password = get_password_hash(payload.new_password)
    user.updated_at = _utcnow()
    db.commit()

    return MessageResponse(
        message="Password reset successfully. You can now login with your new password.",
        success=True,
    )


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user's profile information."""
    return current_user


@router.get("/google/auth-url")
def get_google_auth_url():
    """Return Google OAuth authorization URL for user login."""
    if not settings.google_oauth_client_id or not settings.google_oauth_client_secret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Google OAuth is not configured.",
        )

    google_auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={settings.google_oauth_client_id}&"
        f"redirect_uri={settings.google_oauth_redirect_uri}&"
        "response_type=code&"
        "scope=openid%20email%20profile&"
        "access_type=offline"
    )
    return {"auth_url": google_auth_url}


@router.post("/google/callback", response_model=TokenResponse)
async def google_oauth_callback(request: GoogleOAuthCallback, db: Session = Depends(get_db)):
    """Exchange Google OAuth authorization code for application JWT tokens."""
    if not settings.google_oauth_client_id or not settings.google_oauth_client_secret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Google OAuth is not configured",
        )

    try:
        token_response = requests.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": request.code,
                "client_id": settings.google_oauth_client_id,
                "client_secret": settings.google_oauth_client_secret,
                "redirect_uri": settings.google_oauth_redirect_uri,
                "grant_type": "authorization_code",
            },
            timeout=15,
        )

        if token_response.status_code != 200:
            error_data = (
                token_response.json()
                if "application/json" in token_response.headers.get("content-type", "")
                else {}
            )
            error_msg = error_data.get("error_description", token_response.text)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Google token exchange failed: {error_msg}",
            )

        tokens = token_response.json()
        userinfo_response = requests.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
            timeout=15,
        )
        if userinfo_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get Google user info",
            )

        user_info = userinfo_response.json()
        email = user_info.get("email")
        name = user_info.get("name", "")
        google_id = user_info.get("id")

        if not email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not get email from Google account",
            )

        user = db.query(User).filter(User.email == email).first()
        if not user:
            base_username = email.split("@")[0]
            username = base_username
            counter = 1
            while db.query(User).filter(User.username == username).first():
                username = f"{base_username}{counter}"
                counter += 1

            user = User(
                username=username,
                email=email,
                full_name=name,
                role="student",
                is_active=True,
                is_verified=True,
                hashed_password=get_password_hash(google_id or generate_token()),
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        else:
            if not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Account is disabled",
                )
            if not user.is_verified:
                user.is_verified = True
            if name and not user.full_name:
                user.full_name = name
            user.last_login = _utcnow()
            db.commit()
            db.refresh(user)

        access_token = create_access_token({"sub": user.username})
        refresh_token = create_refresh_token({"sub": user.username})

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            user=UserResponse.model_validate(user),
        )
    except requests.RequestException as exc:
        logger.error("Google OAuth request failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to authenticate with Google",
        ) from exc

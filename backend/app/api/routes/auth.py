from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import create_access_token, get_current_user, hash_password, verify_password
from app.models.models import User, UserProfile
from app.schemas.schemas import TokenResponse, UserLogin, UserProfileUpdate, UserRegister

router = APIRouter(prefix="/auth", tags=["Authentication & Profile"])
settings = get_settings()


def _serialize_user(user: User) -> dict:
    p = user.profile
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "profile": {
            "phone": p.phone if p else "",
            "preferred_language": p.preferred_language if p else "en",
            "preferred_unit": p.preferred_unit if p else "sqft",
            "city": p.city if p else "Bengaluru",
            "state": p.state if p else "Karnataka",
            "country": p.country if p else "India",
            "notifications_enabled": p.notifications_enabled if p else True,
        },
    }


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")

    allowed_role = payload.role if payload.role in {"user", "architect"} else "user"
    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role=allowed_role,
        is_active=True,
    )
    db.add(user)
    db.flush()

    profile = UserProfile(
        user_id=user.id,
        city=payload.city,
        preferred_language=payload.preferred_language,
    )
    db.add(profile)
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=str(user.id), role=user.role)
    return TokenResponse(access_token=token, user=_serialize_user(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled.")

    token = create_access_token(subject=str(user.id), role=user.role)
    return TokenResponse(access_token=token, user=_serialize_user(user))


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return _serialize_user(current_user)


@router.put("/profile")
def update_profile(
    payload: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name:
        current_user.full_name = payload.full_name.strip()
    profile = current_user.profile
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)
        db.flush()

    for field in ["phone", "preferred_language", "preferred_unit", "city", "state", "country", "notifications_enabled"]:
        val = getattr(payload, field)
        if val is not None:
            setattr(profile, field, val)

    db.commit()
    db.refresh(current_user)
    return _serialize_user(current_user)


@router.get("/system-status")
def system_status():
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database_backend": "SQLite (Local)" if settings.is_sqlite else "PostgreSQL / PostGIS",
        "integrations": {
            "gemini_llm": bool(settings.GEMINI_API_KEY),
            "openai_llm": bool(settings.OPENAI_API_KEY),
            "google_maps": bool(settings.GOOGLE_MAPS_API_KEY),
            "redis_cache": bool(settings.REDIS_URL),
            "panchanga_astronomical_engine": True,
            "parametric_cad_renderer": True,
        },
        "disclaimer": "When external AI or Google Maps keys are unset, BuildWise AI runs in transparent local/fallback mode and labels indicative data accordingly.",
    }

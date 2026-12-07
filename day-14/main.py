
import os
from datetime import datetime, timedelta, timezone
from typing import Generator

import jwt
from jwt.exceptions import InvalidTokenError

from fastapi import (
    Depends,
    FastAPI,
    HTTPException,
    status,
)
from fastapi.security import (
    OAuth2PasswordBearer,
    OAuth2PasswordRequestForm,
)

from pydantic import BaseModel, ConfigDict, Field

from pwdlib import PasswordHash

from sqlalchemy import String, create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    Session,
    mapped_column,
    sessionmaker,
)


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./auth.db"
)

SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "local-development-only-change-this-secret"
)

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 15

ISSUER = "ai-roadmap-api"
AUDIENCE = "ai-roadmap-client"

connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}


# --------------------------------------------------
# 2. DATABASE
# --------------------------------------------------

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


# --------------------------------------------------
# 3. USER DATABASE MODEL
# --------------------------------------------------

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(20),
        default="user",
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
    )


Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# 4. PASSWORD HASHING
# --------------------------------------------------

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password,
    )


# --------------------------------------------------
# 5. PYDANTIC SCHEMAS
# --------------------------------------------------

class UserCreate(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=50,
    )

    email: str = Field(
        min_length=5,
        max_length=255,
    )

    password: str = Field(
        min_length=8,
        max_length=128,
    )


class UserResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    username: str
    email: str
    role: str
    is_active: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


# --------------------------------------------------
# 6. FASTAPI + OAUTH2
# --------------------------------------------------

app = FastAPI(
    title="Authentication API",
    version="1.0.0",
)

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/token"
)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# --------------------------------------------------
# 7. JWT GENERATION
# --------------------------------------------------

def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": now,
        "exp": now + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        ),
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

    return token


# --------------------------------------------------
# 8. AUTHENTICATE USER
# --------------------------------------------------

def authenticate_user(
    db: Session,
    username: str,
    password: str,
):
    statement = select(User).where(
        User.username == username
    )

    user = db.scalar(statement)

    if user is None:
        return None

    if not verify_password(
        password,
        user.hashed_password,
    ):
        return None

    return user


# --------------------------------------------------
# 9. REGISTER USER
# --------------------------------------------------

@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
):
    user = User(
        username=payload.username,
        email=payload.email,
        hashed_password=hash_password(
            payload.password
        ),
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Username or email already exists",
        )

    db.refresh(user)

    return user


# --------------------------------------------------
# 10. LOGIN AND CREATE ACCESS TOKEN
# --------------------------------------------------

@app.post(
    "/auth/token",
    response_model=TokenResponse,
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = authenticate_user(
        db,
        form_data.username,
        form_data.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }


# --------------------------------------------------
# 11. VERIFY TOKEN AND GET CURRENT USER
# --------------------------------------------------

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            audience=AUDIENCE,
        )

        subject = payload.get("sub")

        if subject is None:
            raise credentials_exception

        user_id = int(subject)

    except (InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    user = db.get(User, user_id)

    if user is None:
        raise credentials_exception

    return user


# --------------------------------------------------
# 12. CHECK ACTIVE ACCOUNT
# --------------------------------------------------

def get_current_active_user(
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Inactive account",
        )

    return current_user


# --------------------------------------------------
# 13. ROLE-BASED AUTHORIZATION
# --------------------------------------------------

def require_admin(
    current_user: User = Depends(
        get_current_active_user
    ),
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required",
        )

    return current_user


# --------------------------------------------------
# 14. PROTECTED ROUTES
# --------------------------------------------------

@app.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(
        get_current_active_user
    ),
):
    return current_user


@app.get("/admin")
def admin_dashboard(
    admin: User = Depends(require_admin),
):
    return {
        "message": "Welcome to admin dashboard",
        "admin": admin.username,
    }


@app.get("/")
def health_check():
    return {
        "message": "Authentication API running"
    }

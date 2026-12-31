import hashlib
import secrets
from datetime import timedelta

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db
from .models import Author, FailedLogin, LoginSession, now

MIN_PASSWORD = 12
MAX_FAILURES = 10
FAILURE_WINDOW = timedelta(minutes=5)

hasher = PasswordHasher()
# Checked when the email is unknown, so both cases take equally long.
DUMMY_HASH = hasher.hash(secrets.token_hex())
bearer = HTTPBearer(auto_error=False)


def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def set_author(db: Session, email: str, password: str) -> Author:
    """Create the author, or change the password and end every open session."""
    email = email.strip().lower()
    if "@" not in email:
        raise ValueError("That is not an email address.")
    if len(password) < MIN_PASSWORD:
        raise ValueError(f"The password needs at least {MIN_PASSWORD} characters.")
    author = db.scalar(select(Author).where(Author.email == email))
    if author is None:
        author = Author(email=email)
        db.add(author)
    author.password_hash = hasher.hash(password)
    db.flush()
    db.execute(delete(LoginSession).where(LoginSession.author_id == author.id))
    db.commit()
    return author


def log_in(db: Session, email: str, password: str) -> str:
    author = db.scalar(select(Author).where(Author.email == email.lower()))
    if author:
        # Stored in the database, so the limit also holds with several server processes.
        db.execute(delete(FailedLogin).where(FailedLogin.at < now() - FAILURE_WINDOW))
        count = select(func.count()).where(FailedLogin.author_id == author.id)
        if db.scalar(count) >= MAX_FAILURES:
            raise HTTPException(429, "Too many attempts. Try again in a few minutes.")
    try:
        hasher.verify(author.password_hash if author else DUMMY_HASH, password)
        correct = author is not None
    except (VerificationError, InvalidHashError):
        correct = False
    if not correct:
        if author:
            db.add(FailedLogin(author_id=author.id))
            db.commit()
        raise HTTPException(401, "Email or password is wrong.")
    db.execute(delete(FailedLogin).where(FailedLogin.author_id == author.id))

    token = secrets.token_urlsafe(32)
    db.execute(delete(LoginSession).where(LoginSession.expires_at < now()))
    db.add(
        LoginSession(
            token_hash=digest(token),
            author_id=author.id,
            expires_at=now() + timedelta(days=settings.session_days),
        )
    )
    db.commit()
    return token


def log_out(db: Session, token: str) -> None:
    db.execute(delete(LoginSession).where(LoginSession.token_hash == digest(token)))
    db.commit()


def current_author(
    token: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)
) -> Author:
    author = None
    if token:
        author = db.scalar(
            select(Author)
            .join(LoginSession, LoginSession.author_id == Author.id)
            .where(
                LoginSession.token_hash == digest(token.credentials),
                LoginSession.expires_at > now(),
            )
        )
    if author is None:
        raise HTTPException(401, "Log in first.", {"WWW-Authenticate": "Bearer"})
    return author

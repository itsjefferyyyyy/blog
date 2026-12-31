from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import articles, auth
from .config import settings
from .db import Base, SessionLocal, engine, get_db
from .models import Author
from .schemas import AuthorOut, LoginIn, TokenOut


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    if settings.author_email and settings.author_password:
        with SessionLocal() as db:
            if db.scalar(select(Author.id).limit(1)) is None:
                auth.set_author(db, settings.author_email, settings.author_password)
    yield


app = FastAPI(title="Itsjefffff API", lifespan=lifespan)
app.include_router(articles.public)
app.include_router(articles.admin)


@app.get("/api/health")
def health(db: Session = Depends(get_db)) -> dict[str, str]:
    db.execute(select(1))
    return {"status": "ok"}


@app.post("/api/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)) -> TokenOut:
    return TokenOut(
        access_token=auth.log_in(db, data.email, data.password),
        expires_in=settings.session_days * 86400,
    )


@app.post("/api/auth/logout", status_code=204)
def logout(
    token: HTTPAuthorizationCredentials | None = Depends(auth.bearer),
    db: Session = Depends(get_db),
) -> None:
    if token:
        auth.log_out(db, token.credentials)


@app.get("/api/auth/me")
def me(author: Author = Depends(auth.current_author)) -> AuthorOut:
    return AuthorOut.model_validate(author)

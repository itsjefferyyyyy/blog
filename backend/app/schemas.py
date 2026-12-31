from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from .models import Status, Topic


def text(max_length: int, **rules):
    return Annotated[str, StringConstraints(strip_whitespace=True, max_length=max_length, **rules)]


class ArticleIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Without a slug, the address comes from the title.
    slug: text(100, pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$") | None = None
    title: text(200, min_length=1)
    summary: text(400) = ""
    topic: Topic
    # Empty, a path on this site or an https address.
    cover_image: text(500, pattern=r"^$|^/([^/\\\s]\S*)?$|^https://\S+$") = ""
    cover_alt: text(300) = ""
    body: Annotated[str, StringConstraints(max_length=200_000)] = ""
    status: Status = Status.draft


class ArticleCard(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    summary: str
    topic: Topic
    cover_image: str
    cover_alt: str
    status: Status
    published_at: datetime | None
    updated_at: datetime


class ArticleOut(ArticleCard):
    body: str


class ImageOut(BaseModel):
    url: str


class ArticlePage(BaseModel):
    items: list[ArticleCard]
    total: int


class PublicArticle(ArticleOut):
    related: list[ArticleCard]


class LoginIn(BaseModel):
    email: text(320)
    password: Annotated[str, StringConstraints(max_length=1024)]


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class AuthorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: str

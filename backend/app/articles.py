import re
import unicodedata

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .auth import current_author
from .db import get_db
from .models import Article, Status, Topic, now
from .schemas import ArticleCard, ArticleIn, ArticleOut, ArticlePage, PublicArticle

public = APIRouter(prefix="/api/articles", tags=["articles"])
admin = APIRouter(
    prefix="/api/admin/articles", tags=["writing"], dependencies=[Depends(current_author)]
)
LIVE = Article.status == Status.published
NEWEST = (Article.published_at.desc(), Article.id.desc())


def slugify(title: str) -> str:
    plain = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    plain = re.sub(r"['’]", "", plain)
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")[:100].strip("-") or "article"


def free_slug(db: Session, title: str, own_id: int | None = None) -> str:
    base = slug = slugify(title)
    number = 1
    while db.scalar(select(Article.id).where(Article.slug == slug, Article.id != (own_id or 0))):
        number += 1
        slug = f"{base}-{number}"
    return slug


@public.get("")
def list_articles(
    topic: Topic | None = None,
    q: str = Query("", max_length=100),
    limit: int = Query(24, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> ArticlePage:
    where = [LIVE]
    if topic:
        where.append(Article.topic == topic)
    for word in q.split():
        where.append(
            or_(
                *(
                    field.icontains(word, autoescape=True)
                    for field in (Article.title, Article.summary, Article.body)
                )
            )
        )
    total = db.scalar(select(func.count()).select_from(Article).where(*where))
    items = db.scalars(select(Article).where(*where).order_by(*NEWEST).limit(limit).offset(offset))
    return ArticlePage(items=[ArticleCard.model_validate(a) for a in items], total=total)


@public.get("/{slug}")
def read_article(slug: str, db: Session = Depends(get_db)) -> PublicArticle:
    article = db.scalar(select(Article).where(Article.slug == slug, LIVE))
    if article is None:
        raise HTTPException(404, "Article not found.")
    related = db.scalars(
        select(Article)
        .where(LIVE, Article.id != article.id)
        .order_by((Article.topic == article.topic).desc(), *NEWEST)
        .limit(3)
    )
    return PublicArticle(
        **ArticleOut.model_validate(article).model_dump(),
        related=[ArticleCard.model_validate(a) for a in related],
    )


def get_own(article_id: int, db: Session = Depends(get_db)) -> Article:
    article = db.get(Article, article_id)
    if article is None:
        raise HTTPException(404, "Article not found.")
    return article


@admin.get("")
def list_own(db: Session = Depends(get_db)) -> list[ArticleCard]:
    return [
        ArticleCard.model_validate(a)
        for a in db.scalars(select(Article).order_by(Article.updated_at.desc(), Article.id.desc()))
    ]


def choose_slug(db: Session, article: Article, data: ArticleIn) -> str:
    if data.slug is None:
        # Links to a published article must keep working, and imported ones keep their file name.
        if article.slug and (article.published_at or article.title == data.title):
            return article.slug
        return free_slug(db, data.title, article.id)
    if data.slug != article.slug:
        if article.published_at:
            raise HTTPException(409, "The address cannot change after publishing.")
        if db.scalar(select(Article.id).where(Article.slug == data.slug)):
            raise HTTPException(409, "Another article already uses this address.")
    return data.slug


def save(db: Session, article: Article, data: ArticleIn) -> ArticleOut:
    article.slug = choose_slug(db, article, data)
    for key, value in data.model_dump(exclude={"slug"}).items():
        setattr(article, key, value)
    if data.status == Status.published:
        if not data.body.strip():
            raise HTTPException(422, "Write some text before you publish.")
        article.published_at = article.published_at or now()
    db.add(article)
    db.commit()
    return ArticleOut.model_validate(article)


@admin.post("", status_code=201)
def create(data: ArticleIn, db: Session = Depends(get_db)) -> ArticleOut:
    return save(db, Article(), data)


@admin.get("/{article_id}")
def read_own(article: Article = Depends(get_own)) -> ArticleOut:
    return ArticleOut.model_validate(article)


@admin.put("/{article_id}")
def update(
    data: ArticleIn, article: Article = Depends(get_own), db: Session = Depends(get_db)
) -> ArticleOut:
    return save(db, article, data)


@admin.delete("/{article_id}", status_code=204)
def remove(article: Article = Depends(get_own), db: Session = Depends(get_db)) -> None:
    db.delete(article)
    db.commit()

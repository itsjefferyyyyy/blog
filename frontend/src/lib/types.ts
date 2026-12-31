export type ArticleStatus = "draft" | "published";

export interface ArticleSummary {
  id: number;
  slug: string;
  title: string;
  summary: string;
  topic: string;
  cover_image: string;
  cover_alt: string;
  status: ArticleStatus;
  published_at: string | null;
  updated_at: string;
}

export interface Article extends ArticleSummary {
  body: string;
}

export interface PublicArticle extends Article {
  related: ArticleSummary[];
}

export interface ArticleList {
  items: ArticleSummary[];
  total: number;
}

/** The fields the author can change. */
export type ArticleInput = Pick<
  Article,
  "title" | "summary" | "topic" | "cover_image" | "cover_alt" | "body" | "status"
>;

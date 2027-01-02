import type { Metadata } from "next";
import Link from "next/link";
import { ArticleCard } from "@/components/article-card";
import { SearchBox } from "@/components/search-box";
import { listArticles } from "@/lib/api";

export const metadata: Metadata = { title: "All articles" };

const PAGE_SIZE = 12;

type Props = PageProps<"/articles">;

async function readParams(searchParams: Props["searchParams"]) {
  const params = await searchParams;
  const first = (value: string | string[] | undefined) => (Array.isArray(value) ? value[0] : value);
  const page = Number(first(params.page) ?? 1);
  return {
    q: (first(params.q) ?? "").trim().slice(0, 100),
    page: Number.isSafeInteger(page) && page > 0 ? Math.min(page, 10_000) : 1,
  };
}

function articlesUrl(params: { q?: string; page?: number }) {
  const query = new URLSearchParams();
  if (params.q) query.set("q", params.q);
  if (params.page && params.page > 1) query.set("page", String(params.page));
  return query.size ? `/articles?${query}` : "/articles";
}

export default async function ArticlesPage({ searchParams }: Props) {
  const { q, page } = await readParams(searchParams);
  const { items, total } = await listArticles({
    q,
    limit: PAGE_SIZE,
    offset: (page - 1) * PAGE_SIZE,
  });

  return (
    <main className="container articles">
      <div className="articles-head">
        <h1 className="page-title">All articles</h1>
        <SearchBox query={q} />
      </div>

      <p role="status" className="visually-hidden">
        {total === 1 ? "1 article" : `${total} articles`}
      </p>
      {items.length > 0 ? (
        <div className="card-grid">
          {items.map((article) => (
            <ArticleCard key={article.id} article={article} />
          ))}
        </div>
      ) : (
        <p className="empty">
          {q
            ? "No articles match your search. Try another word."
            : "There are no articles here yet."}
        </p>
      )}

      {(page > 1 || page * PAGE_SIZE < total) && (
        <nav aria-label="Pages" className="pages">
          {page > 1 && (
            <Link href={articlesUrl({ q, page: page - 1 })} className="button">
              Newer articles
            </Link>
          )}
          {page * PAGE_SIZE < total && (
            <Link href={articlesUrl({ q, page: page + 1 })} className="button">
              Older articles
            </Link>
          )}
        </nav>
      )}
    </main>
  );
}

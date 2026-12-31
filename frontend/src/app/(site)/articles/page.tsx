import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArticleCard } from "@/components/article-card";
import { SearchBox } from "@/components/search-box";
import { listArticles } from "@/lib/api";
import { TOPICS, findTopic } from "@/lib/topics";

const PAGE_SIZE = 12;

type Props = PageProps<"/articles">;

async function readParams(searchParams: Props["searchParams"]) {
  const params = await searchParams;
  const first = (value: string | string[] | undefined) => (Array.isArray(value) ? value[0] : value);
  const page = Number(first(params.page) ?? 1);
  return {
    topic: first(params.topic),
    q: (first(params.q) ?? "").trim().slice(0, 100),
    page: Number.isSafeInteger(page) && page > 0 ? Math.min(page, 10_000) : 1,
  };
}

function articlesUrl(params: { topic?: string; q?: string; page?: number }) {
  const query = new URLSearchParams();
  if (params.topic) query.set("topic", params.topic);
  if (params.q) query.set("q", params.q);
  if (params.page && params.page > 1) query.set("page", String(params.page));
  return query.size ? `/articles?${query}` : "/articles";
}

export async function generateMetadata({ searchParams }: Props): Promise<Metadata> {
  const { topic } = await readParams(searchParams);
  const found = findTopic(topic);
  return { title: found?.name ?? "All articles", description: found?.description };
}

export default async function ArticlesPage({ searchParams }: Props) {
  const { topic, q, page } = await readParams(searchParams);
  const current = findTopic(topic);
  if (topic && !current) notFound();

  const { items, total } = await listArticles({
    topic,
    q,
    limit: PAGE_SIZE,
    offset: (page - 1) * PAGE_SIZE,
  });

  return (
    <main className="container articles">
      <h1 className="page-title">{current?.name ?? "All articles"}</h1>
      <div className="filters">
        <nav aria-label="Topics" className="filter-list">
          <Link href={articlesUrl({ q })} className="filter" aria-current={current ? undefined : "true"}>
            All
          </Link>
          {TOPICS.map(({ slug, name }) => (
            <Link
              key={slug}
              href={articlesUrl({ topic: slug, q })}
              className="filter"
              aria-current={slug === topic ? "true" : undefined}
            >
              {name}
            </Link>
          ))}
        </nav>
        <SearchBox key={topic ?? "all"} topic={topic} query={q} />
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
            ? "No articles match your search. Try another word or topic."
            : "There are no articles here yet."}
        </p>
      )}

      {(page > 1 || page * PAGE_SIZE < total) && (
        <nav aria-label="Pages" className="pages">
          {page > 1 && (
            <Link href={articlesUrl({ topic, q, page: page - 1 })} className="button">
              Newer articles
            </Link>
          )}
          {page * PAGE_SIZE < total && (
            <Link href={articlesUrl({ topic, q, page: page + 1 })} className="button">
              Older articles
            </Link>
          )}
        </nav>
      )}
    </main>
  );
}

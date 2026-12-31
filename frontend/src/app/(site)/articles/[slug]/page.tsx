import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Cover } from "@/components/cover";
import { Markdown } from "@/components/markdown";
import { getArticle } from "@/lib/api";
import { formatMonth } from "@/lib/format";
import { tableOfContents } from "@/lib/headings";
import { coverAlt, coverFor, topicName } from "@/lib/topics";

type Props = PageProps<"/articles/[slug]">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const article = await getArticle((await params).slug);
  if (!article) return {};
  const description = article.summary || undefined;
  return {
    title: article.title,
    description,
    alternates: { canonical: `/articles/${article.slug}` },
    openGraph: {
      type: "article",
      title: article.title,
      description,
      publishedTime: article.published_at ?? undefined,
      images: [coverFor(article)],
    },
  };
}

export default async function ArticlePage({ params }: Props) {
  const article = await getArticle((await params).slug);
  if (!article) notFound();

  const { related } = article;
  const headings = tableOfContents(article.body);

  return (
    <main>
      {headings.length > 1 && (
        <div className="toc">
          <details className="container">
            <summary>
              <span>In this article</span>
              <svg aria-hidden="true" width="18" height="18" viewBox="0 0 18 18">
                <path d="M3 6l6 6 6-6" fill="none" stroke="currentColor" strokeWidth="1.8" />
              </svg>
            </summary>
            <ol>
              {headings.map((heading) => (
                <li key={heading.id}>
                  <a href={`#${heading.id}`}>{heading.text}</a>
                </li>
              ))}
            </ol>
          </details>
        </div>
      )}

      <header className="container article-head">
        <h1>{article.title}</h1>
        <p>
          <Link href={`/articles?topic=${article.topic}`}>{topicName(article.topic)}</Link>
          {article.published_at && (
            <>
              ,{" "}
              <time dateTime={article.published_at}>{formatMonth(article.published_at, "long")}</time>
            </>
          )}
        </p>
      </header>

      <div className="container article-cover">
        <div>
          <Cover
            src={coverFor(article)}
            alt={coverAlt(article)}
            sizes="(max-width: 1180px) 100vw, 1070px"
            preload
          />
        </div>
      </div>

      <div className="container article-columns">
        <article>
          <Markdown>{article.body}</Markdown>
        </article>
        {related.length > 0 && (
          <aside>
            <h2>Related articles</h2>
            {related.map((item) => (
              <Link key={item.id} href={`/articles/${item.slug}`} className="related">
                <span className="related-meta">
                  {topicName(item.topic)}, {formatMonth(item.published_at)}
                </span>
                <span className="related-title">{item.title}</span>
              </Link>
            ))}
          </aside>
        )}
      </div>
    </main>
  );
}

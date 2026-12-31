import Link from "next/link";
import { ArticleCard } from "@/components/article-card";
import { Cover } from "@/components/cover";
import { listArticles } from "@/lib/api";
import { SITE_TAGLINE } from "@/lib/site";
import { COVERS, TOPICS, coverAlt, coverFor } from "@/lib/topics";

export default async function HomePage() {
  const { items } = await listArticles({ limit: 4 });
  const [newest, ...latest] = items;

  return (
    <main>
      <section className="hero-wrap">
        <div className="hero">
          <Cover
            src={newest ? coverFor(newest) : COVERS[0].path}
            alt={newest ? coverAlt(newest) : ""}
            sizes="100vw"
            preload
          />
          <div className="hero-shade" />
          <div className="hero-text">
            <h1>{newest?.title ?? SITE_TAGLINE}</h1>
            {newest ? (
              <>
                {newest.summary && <p>{newest.summary}</p>}
                <Link href={`/articles/${newest.slug}`} className="button button-white">
                  Read article
                </Link>
              </>
            ) : (
              <p>The first articles are on their way.</p>
            )}
          </div>
        </div>
      </section>

      {latest.length > 0 && (
        <section className="container section">
          <div className="section-head">
            <h2 className="section-title">Latest articles</h2>
            <Link href="/articles" className="button">
              All articles
            </Link>
          </div>
          <div className="card-grid">
            {latest.map((article) => (
              <ArticleCard key={article.id} article={article} />
            ))}
          </div>
        </section>
      )}

      <section className="topics">
        <div className="container">
          <h2 className="section-title">Pick a topic</h2>
          {TOPICS.map((topic) => (
            <Link key={topic.slug} href={`/articles?topic=${topic.slug}`} className="topic-row">
              <span className="topic-image">
                <Cover src={topic.cover} sizes="96px" />
              </span>
              <span className="topic-text">
                <span className="topic-name">{topic.name}</span>
                <span className="topic-description">{topic.description}</span>
              </span>
            </Link>
          ))}
        </div>
      </section>

      <section className="container section">
        <p className="statement">
          You do not need a degree to follow along. Every article starts with the idea, then shows
          how it works, then goes into detail for those who want it.
        </p>
      </section>
    </main>
  );
}

import Link from "next/link";
import { formatMonth } from "@/lib/format";
import { coverFor, topicName } from "@/lib/topics";
import type { ArticleSummary } from "@/lib/types";
import { Cover } from "./cover";

export function ArticleCard({ article }: { article: ArticleSummary }) {
  return (
    <Link href={`/articles/${article.slug}`} className="card">
      <span className="card-image">
        <Cover src={coverFor(article)} sizes="(max-width: 720px) 100vw, 420px" />
      </span>
      <span className="card-meta">
        <span>{formatMonth(article.published_at)}</span>
        <span>{topicName(article.topic)}</span>
      </span>
      <span className="card-title">{article.title}</span>
      <span className="card-more">Read article</span>
    </Link>
  );
}

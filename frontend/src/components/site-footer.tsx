import Link from "next/link";
import { SITE_TAGLINE } from "@/lib/site";

export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="container site-footer-inner">
        <p>{SITE_TAGLINE}</p>
        <nav aria-label="Footer">
          <Link href="/articles">Articles</Link>
          <Link href="/login">Author login</Link>
        </nav>
      </div>
    </footer>
  );
}

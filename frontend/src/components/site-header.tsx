import Link from "next/link";
import { getSessionToken } from "@/lib/api";
import { SITE_NAME } from "@/lib/site";
import { NavLink } from "./nav-link";

export async function SiteHeader() {
  // Only decides which link to show. The pages behind it check the login itself.
  const hasSession = Boolean(await getSessionToken());

  return (
    <header className="site-header container">
      <Link href="/" className="site-name">
        {SITE_NAME}
      </Link>
      <nav aria-label="Main" className="site-nav">
        <NavLink href="/">Home</NavLink>
        <NavLink href="/articles">Articles</NavLink>
        {hasSession ? (
          <NavLink href="/write">Write</NavLink>
        ) : (
          <NavLink href="/login">Log in</NavLink>
        )}
      </nav>
    </header>
  );
}

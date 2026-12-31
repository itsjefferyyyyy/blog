import GithubSlugger from "github-slugger";
import type { Root } from "mdast";
import { toString } from "mdast-util-to-string";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import remarkParse from "remark-parse";
import { unified } from "unified";
import { visit } from "unist-util-visit";

export interface Heading {
  id: string;
  text: string;
}

/**
 * Gives every heading an id. The page has its own h1, so a "#" heading in the
 * text becomes an h2. Used for both the text and its table of contents, which
 * keeps the links and their targets in step.
 */
export function remarkHeadings() {
  return (tree: Root) => {
    const slugger = new GithubSlugger();
    visit(tree, "heading", (node) => {
      if (node.depth === 1) node.depth = 2;
      node.data = {
        ...node.data,
        hProperties: { id: slugger.slug(toString(node)) || "section" },
      };
    });
  };
}

const parser = unified().use(remarkParse).use(remarkGfm).use(remarkMath);

export function tableOfContents(markdown: string): Heading[] {
  const tree = parser.parse(markdown);
  remarkHeadings()(tree);
  const headings: Heading[] = [];
  visit(tree, "heading", (node) => {
    if (node.depth === 2) {
      headings.push({ id: String(node.data?.hProperties?.id), text: toString(node) });
    }
  });
  return headings;
}

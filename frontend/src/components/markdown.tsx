import "katex/dist/katex.min.css";
import ReactMarkdown, { type Components } from "react-markdown";
import rehypeHighlight from "rehype-highlight";
import rehypeKatex from "rehype-katex";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import { remarkHeadings } from "@/lib/headings";
import { DoubleSlitFigure } from "./double-slit-figure";

/** Interactive figures. In Markdown: an empty code block with the name as its language. */
const FIGURES: Record<string, React.ComponentType> = {
  "double-slit": DoubleSlitFigure,
};

const components: Components = {
  pre({ node, children }) {
    const code = node?.children[0];
    if (code?.type === "element") {
      const classes = code.properties.className;
      const name = Object.keys(FIGURES).find(
        (key) => Array.isArray(classes) && classes.includes(`language-${key}`),
      );
      if (name) {
        const Figure = FIGURES[name];
        return <Figure />;
      }
    }
    return <pre tabIndex={0}>{children}</pre>;
  },
  table({ children }) {
    return (
      <div className="table-scroll" tabIndex={0}>
        <table>{children}</table>
      </div>
    );
  },
  img({ src, alt }) {
    // The size of a picture inside the text is unknown, so next/image does not fit.
    // eslint-disable-next-line @next/next/no-img-element
    return <img src={src} alt={alt ?? ""} loading="lazy" />;
  },
};

export function Markdown({ children }: { children: string }) {
  return (
    <div className="prose">
      <ReactMarkdown
        remarkPlugins={[remarkGfm, remarkMath, remarkHeadings]}
        rehypePlugins={[rehypeKatex, [rehypeHighlight, { plainText: Object.keys(FIGURES) }]]}
        components={components}
      >
        {children}
      </ReactMarkdown>
    </div>
  );
}

export const TOPICS = [
  {
    slug: "programming",
    name: "Programming",
    description: "How code works, and why it sometimes does not.",
    cover: "/covers/code.jpg",
  },
  {
    slug: "it",
    name: "IT",
    description: "The machines and networks behind everyday things.",
    cover: "/covers/servers.jpg",
  },
  {
    slug: "ai",
    name: "AI",
    description: "What models do, in plain words.",
    cover: "/covers/descent.jpg",
  },
  {
    slug: "neurotechnology",
    name: "Neurotechnology",
    description: "Where electronics meet the brain.",
    cover: "/covers/neuron.jpg",
  },
  {
    slug: "physics",
    name: "Physics",
    description: "The rules underneath everything else.",
    cover: "/covers/interference.jpg",
  },
] as const;

/** Pictures that ship with the site and can be picked in the editor. */
export const COVERS = [
  {
    path: "/covers/interference.jpg",
    name: "Crossing waves",
    alt: "Two waves crossing and forming bright and dark bands",
  },
  {
    path: "/covers/neuron.jpg",
    name: "Nerve cell",
    alt: "Drawing of a nerve cell with many branches",
  },
  {
    path: "/covers/descent.jpg",
    name: "Path down a valley",
    alt: "A path of points leading down into a valley",
  },
  {
    path: "/covers/distribution.jpg",
    name: "Bar chart",
    alt: "Bars of different heights, the tallest one in yellow",
  },
  {
    path: "/covers/code.jpg",
    name: "Lines of code",
    alt: "Coloured blocks arranged like lines of code",
  },
  {
    path: "/covers/servers.jpg",
    name: "City of blocks",
    alt: "Rows of red and yellow blocks, like a city from above",
  },
] as const;

export function findTopic(slug: string | undefined) {
  return TOPICS.find((topic) => topic.slug === slug);
}

export function topicName(slug: string) {
  return findTopic(slug)?.name ?? slug;
}

export function coverFor(article: { cover_image: string; topic: string }) {
  return article.cover_image || findTopic(article.topic)?.cover || COVERS[0].path;
}

export function coverAlt(article: { cover_image: string; cover_alt: string; topic: string }) {
  const path = coverFor(article);
  return article.cover_alt || COVERS.find((cover) => cover.path === path)?.alt || "";
}

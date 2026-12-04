import type { MetadataRoute } from "next";

export default function sitemap(): MetadataRoute.Sitemap {
  const base = "https://entraideboisbriand.com";

  return [
    "",
    "/a-propos",
    "/comment-ca-marche",
    "/confidentialite",
  ].map((path) => ({
    url: `${base}${path}`,
  }));
}

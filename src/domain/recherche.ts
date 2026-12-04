import type { Prisma } from "@prisma/client";

export const TAILLE_PAGE = 20;
export const PAGE_MAX = 1000;

const categories = [
  "vetement", "denree", "enfant", "panier", "autre",
] as const;

type Categorie = typeof categories[number];

export type ParametresRecherche = Record<
  string, string | string[] | undefined
>;

export type Recherche = {
  q: string;
  type: "offre" | "besoin" | undefined;
  categorie: Categorie | undefined;
  tri: "recent" | "ancien";
  page: number;
};

function unique(value: string | string[] | undefined) {
  return typeof value === "string" ? value : "";
}

export function normaliserRecherche(
  params: ParametresRecherche,
): Recherche {
  const type = unique(params.type);
  const categorie = unique(params.categorie);
  const pageBrute = unique(params.page);
  const page = /^[1-9]\d*$/.test(pageBrute)
    ? Math.min(Number(pageBrute), PAGE_MAX)
    : 1;

  return {
    q: unique(params.q).trim().slice(0, 100),
    type: type === "offre" || type === "besoin"
      ? type : undefined,
    categorie: categories.find(c => c === categorie),
    tri: unique(params.tri) === "ancien"
      ? "ancien" : "recent",
    page,
  };
}

export function construireRequete(
  recherche: Recherche,
) {
  const where: Prisma.AnnonceWhereInput = {
    statut: "ouverte",
    masquee: false,
  };

  if (recherche.type) {
    where.type = recherche.type;
  }

  if (recherche.categorie) {
    where.categorie = recherche.categorie;
  }

  if (recherche.q) {
    const texte = recherche.q.replace(
      /[\\%_]/g, caractere => "\\" + caractere,
    );

    where.OR = [
      { titre: { contains: texte, mode: "insensitive" } },
      { detail: { contains: texte, mode: "insensitive" } },
    ];
  }

  const direction = recherche.tri === "ancien"
    ? "asc" : "desc";

  const orderBy: Prisma.AnnonceOrderByWithRelationInput[] = [
    { createdAt: direction },
    { id: direction },
  ];

  return {
    where,
    orderBy,
    skip: (recherche.page - 1) * TAILLE_PAGE,
    take: TAILLE_PAGE,
  };
}

export function urlRecherche(
  recherche: Recherche,
  page = recherche.page,
): string {
  const params = new URLSearchParams();

  if (recherche.q) params.set("q", recherche.q);
  if (recherche.type) params.set("type", recherche.type);
  if (recherche.categorie) {
    params.set("categorie", recherche.categorie);
  }
  if (recherche.tri === "ancien") {
    params.set("tri", "ancien");
  }
  if (page > 1) params.set("page", String(page));

  const query = params.toString();

  return (query ? "/?" + query : "/") + "#annonces";
}

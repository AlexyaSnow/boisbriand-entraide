import { describe, expect, it } from "vitest";
import {
  normaliserRecherche,
  construireRequete,
  urlRecherche,
  PAGE_MAX,
} from "../src/domain/recherche";

describe("Recherche des annonces", () => {
  it("applique les valeurs par defaut", () => {
    const r = normaliserRecherche({});
    expect(r.page).toBe(1);
    expect(r.tri).toBe("recent");
    expect(r.q).toBe("");
  });

  it("normalise les espaces", () => {
    expect(normaliserRecherche({
      q: "  manteau  ",
    }).q).toBe("manteau");
  });

  it("limite la longueur de recherche", () => {
    expect(normaliserRecherche({
      q: "a".repeat(500),
    }).q.length).toBe(100);
  });

  it("ignore les valeurs non autorisees", () => {
    const r = normaliserRecherche({
      type: "inconnu",
      categorie: "inconnue",
      tri: "inconnu",
    });
    expect(r.type).toBeUndefined();
    expect(r.categorie).toBeUndefined();
    expect(r.tri).toBe("recent");
  });

  it("ignore les parametres multiples", () => {
    expect(normaliserRecherche({
      q: ["a", "b"],
    }).q).toBe("");
  });

  it("refuse les pages invalides", () => {
    for (const page of ["0", "-1", "1.5", "abc"]) {
      expect(normaliserRecherche({ page }).page).toBe(1);
    }
  });

  it("limite les pages excessives", () => {
    expect(normaliserRecherche({
      page: "999999999",
    }).page).toBe(PAGE_MAX);
  });

  it("exclut toujours les annonces fermees", () => {
    const r = construireRequete(normaliserRecherche({
      statut: "fermee",
    }));
    expect(r.where.statut).toBe("ouverte");
  });

  it("combine les filtres", () => {
    const r = construireRequete(normaliserRecherche({
      type: "offre",
      categorie: "vetement",
    }));
    expect(r.where).toEqual({
      statut: "ouverte", masquee: false,
      type: "offre",
      categorie: "vetement",
    });
  });

  it("recherche dans le titre et le detail", () => {
    const r = construireRequete(normaliserRecherche({
      q: "manteau",
    }));
    expect(r.where.OR).toEqual([
      { titre: { contains: "manteau", mode: "insensitive" } },
      { detail: { contains: "manteau", mode: "insensitive" } },
    ]);
  });

  it("traite les caracteres LIKE litteralement", () => {
    const r = construireRequete(normaliserRecherche({
      q: "100%_",
    }));
    expect(r.where.OR?.[0]).toEqual({
      titre: {
        contains: "100\\%\\_",
        mode: "insensitive",
      },
    });
  });

  it("pagine par groupes de vingt", () => {
    const r = construireRequete(normaliserRecherche({
      page: "3",
    }));
    expect(r.skip).toBe(40);
    expect(r.take).toBe(20);
  });

  it("assure un tri stable", () => {
    const r = construireRequete(normaliserRecherche({
      tri: "ancien",
    }));
    expect(r.orderBy).toEqual([
      { createdAt: "asc" },
      { id: "asc" },
    ]);
  });

  it("conserve les filtres dans URL", () => {
    const r = normaliserRecherche({
      q: "manteau hiver",
      type: "offre",
      categorie: "vetement",
    });

    expect(urlRecherche(r, 2)).toBe(
      "/?q=manteau+hiver&type=offre&categorie=vetement&page=2#annonces"
    );
  });
});

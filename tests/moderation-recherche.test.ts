import { describe, expect, it } from "vitest";

import {
  construireRequete,
  normaliserRecherche,
} from "../src/domain/recherche";

const scenarios = [
  {},
  { q: "manteau" },
  { type: "offre" },
  { type: "besoin" },
  { categorie: "enfant" },
  { categorie: "panier" },
  { tri: "ancien" },
  { page: "2" },
  { page: "999" },
  {
    q: "hiver",
    type: "offre",
    categorie: "vetement",
    tri: "ancien",
    page: "3",
  },
];

describe("Visibilite publique des annonces", () => {
  for (const params of scenarios) {
    it(`exclut les annonces masquees: ${JSON.stringify(params)}`, () => {
      const recherche = normaliserRecherche(params);
      const requete = construireRequete(recherche);

      expect(requete.where).toMatchObject({
        statut: "ouverte",
        masquee: false,
      });
    });
  }
});

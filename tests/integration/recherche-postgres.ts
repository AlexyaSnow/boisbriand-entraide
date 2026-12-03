import { PrismaClient } from "@prisma/client";
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import {
  normaliserRecherche,
  construireRequete,
} from "../../src/domain/recherche";

const prisma = new PrismaClient();
const prefixe = "TEST-" + randomUUID();
const annulation = new Error("ANNULATION_VOLONTAIRE");

async function main() {
  let total = 0;

  try {
    await prisma.$transaction(async (tx) => {
      const auteur = await tx.user.findFirstOrThrow({
        select: { id: true },
      });

      await tx.annonce.createMany({
        data: [
          {
            titre: prefixe + " Manteau",
            type: "offre",
            categorie: "vetement",
            statut: "ouverte",
            auteurId: auteur.id,
          },
          {
            titre: prefixe + " Jouets",
            type: "besoin",
            categorie: "enfant",
            statut: "ouverte",
            auteurId: auteur.id,
          },
          {
            titre: prefixe + " Fermee",
            type: "offre",
            categorie: "vetement",
            statut: "fermee",
            auteurId: auteur.id,
          },
          {
            titre: prefixe + " 100%_",
            type: "offre",
            categorie: "autre",
            statut: "ouverte",
            auteurId: auteur.id,
          },
        ],
      });

      async function verifier(
        nom: string,
        params: Record<string, string>,
        attendu: number,
      ) {
        const requete = construireRequete(
          normaliserRecherche(params)
        );

        const resultats = await tx.annonce.findMany(requete);

        assert.equal(resultats.length, attendu);
        total++;
        console.log("OK : " + nom);
      }

      await verifier(
        "Exclusion des annonces fermees",
        { q: prefixe }, 3
      );

      await verifier(
        "Recherche insensible a la casse",
        { q: prefixe.toLowerCase() + " manteau" }, 1
      );

      await verifier(
        "Filtrage par type",
        { q: prefixe, type: "besoin" }, 1
      );

      await verifier(
        "Filtrage par categorie",
        { q: prefixe, categorie: "vetement" }, 1
      );

      await verifier(
        "Combinaison des filtres",
        {
          q: prefixe,
          type: "offre",
          categorie: "enfant",
        }, 0
      );

      await verifier(
        "Caracteres LIKE litteraux",
        { q: prefixe + " 100%_" }, 1
      );

      await verifier(
        "Pagination hors resultats",
        { q: prefixe, page: "2" }, 0
      );

      throw annulation;
    });
  } catch (error) {
    if (error !== annulation) throw error;
  }

  const residus = await prisma.annonce.count({
    where: { titre: { startsWith: prefixe } },
  });

  assert.equal(residus, 0);
  console.log("OK : transaction annulee, aucune annonce residuelle");
  console.log(`Integration PostgreSQL : ${total + 1}/8`);
}

main()
  .catch(error => {
    console.error(error);
    process.exitCode = 1;
  })
  .finally(() => prisma.$disconnect());

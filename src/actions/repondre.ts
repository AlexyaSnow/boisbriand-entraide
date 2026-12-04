"use server";

import { Prisma } from "@prisma/client";
import { revalidatePath } from "next/cache";
import { autoriser } from "@/src/lib/autorisation";
import { prisma } from "@/src/lib/prisma";
import { participationAutorisee } from "@/src/lib/participation";

export async function repondreAnnonce(
  annonceId: string,
): Promise<{ ok: true } | { ok: false; message: string }> {
  const acteur = await autoriser("participer");
  if (!acteur) {
    return { ok: false, message: "Connecte-toi avec Google pour répondre." };
  }

  const annonce = await prisma.annonce.findUnique({ where: { id: annonceId } });
  if (!annonce || (annonce.masquee || annonce.statut !== "ouverte")) {
    return { ok: false, message: "Cette annonce n’est plus ouverte." };
  }
  if (annonce.auteurId === acteur.id) {
    return { ok: false, message: "Tu ne peux pas répondre à ta propre annonce." };
  }

  try {
    const creee = await prisma.$transaction(async (tx) => {
    if (!await participationAutorisee(tx, [acteur.id])) return false;

      const verrou = await tx.annonce.updateMany({
        where: {
          id: annonceId,
          statut: "ouverte",
          masquee: false,
          auteurId: { not: acteur.id },
        },
        data: { masquee: false },
      });

      if (verrou.count !== 1) return false;

      await tx.reponse.create({
        data: { annonceId, auteurId: acteur.id },
      });

      return true;
    });

    if (!creee) {
      return {
        ok: false,
        message: "Cette annonce n’est plus ouverte.",
      };
    }
    revalidatePath(`/annonce/${annonceId}`);
    return { ok: true };
  } catch (erreur) {
    if (
      erreur instanceof Prisma.PrismaClientKnownRequestError &&
      erreur.code === "P2002"
    ) {
      return { ok: false, message: "Tu as déjà répondu." };
    }

    throw erreur;
  }
}

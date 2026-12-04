"use server";

import { revalidatePath } from "next/cache";
import { autoriser } from "@/src/lib/autorisation";
import { prisma } from "@/src/lib/prisma";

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
    await prisma.reponse.create({
      data: { annonceId, auteurId: acteur.id },
    });
    revalidatePath(`/annonce/${annonceId}`);
    return { ok: true };
  } catch {
    return { ok: false, message: "Tu as déjà répondu." };
  }
}

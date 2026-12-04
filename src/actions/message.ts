"use server";

import { revalidatePath } from "next/cache";
import { autoriser } from "@/src/lib/autorisation";
import { peutEcrire, validerMessage } from "@/src/domain/message";
import { prisma } from "@/src/lib/prisma";
import { participationAutorisee } from "@/src/lib/participation";

export async function posterMessage(jeton: string, formData: FormData) {
  const acteur = await autoriser("participer");
  if (!acteur) {
    return { ok: false as const, message: "Connecte-toi." };
  }

  const brut = String(formData.get("texte") ?? "");
  const valide = validerMessage(brut);
  if (!valide.ok) return valide;

  const echange = await prisma.echange.findUnique({ where: { jeton } });
  if (!echange) return { ok: false as const, message: "Jeton introuvable." };

  if (!peutEcrire(echange, acteur.id)) {
    return { ok: false as const, message: "Plus de messages sur ce jeton." };
  }

  const poste = await prisma.$transaction(async (tx) => {
    if (!await participationAutorisee(tx, [acteur.id])) return false;

    const verrou = await tx.echange.updateMany({
      where: {
        id: echange.id,
        statut: "ouvert",
        OR: [
          { offrantId: acteur.id },
          { demandeurId: acteur.id },
        ],
      },
      data: { statut: "ouvert" },
    });

    if (verrou.count !== 1) return false;

    await tx.message.create({
      data: {
        echangeId: echange.id,
        auteurId: acteur.id,
        texte: valide.texte,
      },
    });

    return true;
  });

  if (!poste) {
    return {
      ok: false as const,
      message: "Plus de messages sur ce jeton.",
    };
  }

  revalidatePath(`/echange/${jeton}`);
  return { ok: true as const };
}

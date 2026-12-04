"use server";

import { revalidatePath } from "next/cache";
import { autoriser } from "@/src/lib/autorisation";
import { cloturer } from "@/src/domain/echange";
import { prisma } from "@/src/lib/prisma";
import { participationAutorisee } from "@/src/lib/participation";

export async function cloturerJeton(jeton: string, fin: "remis" | "annule") {
  if (fin !== "remis" && fin !== "annule") {
    return { ok: false as const, message: "Statut invalide." };
  }

  const acteur = await autoriser("participer");
  if (!acteur) {
    return { ok: false as const, message: "Connecte-toi." };
  }
  const echange = await prisma.echange.findUnique({ where: { jeton } });
  if (!echange) return { ok: false as const, message: "Jeton introuvable." };
  const membre =
    acteur.id === echange.offrantId || acteur.id === echange.demandeurId;
  if (!membre) return { ok: false as const, message: "Pas ton jeton." };
  if (echange.statut !== "ouvert") {
    return { ok: false as const, message: "Déjà clos." };
  }

  const suite = cloturer(
    {
      jeton: echange.jeton,
      annonceId: echange.annonceId,
      offrantId: echange.offrantId,
      demandeurId: echange.demandeurId,
      statut: echange.statut,
    },
    fin,
  );

  const ferme = await prisma.$transaction(async (tx) => {
    if (!await participationAutorisee(tx, [acteur.id])) return false;

    const resultat = await tx.echange.updateMany({
      where: {
        jeton,
        statut: "ouvert",
        OR: [
          { offrantId: acteur.id },
          { demandeurId: acteur.id },
        ],
      },
      data: { statut: suite.statut },
    });

    if (resultat.count !== 1) return false;

    await tx.annonce.update({
      where: { id: echange.annonceId },
      data: { statut: "fermee" },
    });

    return true;
  });

  if (!ferme) {
    return { ok: false as const, message: "Déjà clos." };
  }

  revalidatePath(`/echange/${jeton}`);
  revalidatePath("/mes-echanges");
  revalidatePath("/");
  return { ok: true as const };
}

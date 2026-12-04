"use server";

import { revalidatePath } from "next/cache";
import { autoriser } from "@/src/lib/autorisation";
import { validerCreneau } from "@/src/domain/creneau";
import { peutEcrire } from "@/src/domain/message";
import { estPointAutorise } from "@/src/domain/points";
import { prisma } from "@/src/lib/prisma";
import { participationAutorisee } from "@/src/lib/participation";

export async function choisirLieuJeton(jeton: string, formData: FormData) {
  const acteur = await autoriser("participer");
  if (!acteur) {
    return { ok: false as const, message: "Connecte-toi." };
  }
  const pointId = String(formData.get("pointId") ?? "");
  const brut = String(formData.get("creneau") ?? "");
  if (!estPointAutorise(pointId)) {
    return { ok: false as const, message: "Lieu hors liste fermée." };
  }
  if (!brut) {
    return { ok: false as const, message: "Choisis un jour et une heure." };
  }
  const quand = new Date(brut);
  if (Number.isNaN(quand.getTime())) {
    return { ok: false as const, message: "Date invalide." };
  }
  const test = validerCreneau(pointId, quand);
  if (!test.ok) return test;

  const echange = await prisma.echange.findUnique({ where: { jeton } });
  if (!echange) return { ok: false as const, message: "Jeton introuvable." };
  if (!peutEcrire(echange, acteur.id)) {
    return { ok: false as const, message: "Tu ne peux plus changer le lieu." };
  }
  const resultat = await prisma.$transaction(async (tx) => {
    if (!await participationAutorisee(tx, [acteur.id])) {
      return { count: 0 };
    }

    return tx.echange.updateMany({
    where: {
      jeton,
      statut: "ouvert",
      OR: [
        { offrantId: acteur.id },
        { demandeurId: acteur.id },
      ],
    },
    data: { pointId, creneauDebut: quand },
  });

  });

  if (resultat.count !== 1) {
    return {
      ok: false as const,
      message: "Tu ne peux plus changer le lieu.",
    };
  }
  revalidatePath(`/echange/${jeton}`);
  return { ok: true as const };
}

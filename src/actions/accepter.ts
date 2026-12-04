"use server";

import { redirect } from "next/navigation";
import { autoriser } from "@/src/lib/autorisation";
import { creerEchange } from "@/src/domain/echange";
import { prisma } from "@/src/lib/prisma";
import { participationAutorisee } from "@/src/lib/participation";

export async function accepterReponse(reponseId: string) {
  const acteur = await autoriser("participer");
  if (!acteur) {
    return { ok: false as const, message: "Connecte-toi." };
  }

  const reponse = await prisma.reponse.findUnique({
    where: { id: reponseId },
    include: { annonce: true },
  });
  if (!reponse || reponse.annonce.auteurId !== acteur.id) {
    return { ok: false as const, message: "Tu ne peux pas accepter cette réponse." };
  }
  if ((reponse.annonce.masquee || reponse.annonce.statut !== "ouverte")) {
    return { ok: false as const, message: "Cette annonce n’est plus ouverte." };
  }

  const auteurId = reponse.annonce.auteurId;
  const autreId = reponse.auteurId;
  const offrantId = reponse.annonce.type === "offre" ? auteurId! : autreId;
  const demandeurId = reponse.annonce.type === "offre" ? autreId : auteurId!;

  const metier = creerEchange({
    annonceId: reponse.annonceId,
    offrantId,
    demandeurId,
  });

  const accepte = await prisma.$transaction(async (tx) => {
    if (!await participationAutorisee(tx, [acteur.id, autreId])) return false;

    const resultat = await tx.annonce.updateMany({
      where: {
        id: reponse.annonceId,
        auteurId: acteur.id,
        statut: "ouverte",
        masquee: false,
      },
      data: { statut: "reservee" },
    });

    if (resultat.count !== 1) return false;

    await tx.echange.create({
      data: {
        jeton: metier.jeton,
        annonceId: reponse.annonceId,
        offrantId,
        demandeurId,
        statut: "ouvert",
      },
    });

    return true;
  });

  if (!accepte) {
    return {
      ok: false as const,
      message: "Cette annonce n’est plus disponible.",
    };
  }

  redirect(`/echange/${metier.jeton}`);
}

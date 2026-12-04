"use server";

import { revalidatePath } from "next/cache";
import { autoriser } from "@/src/lib/autorisation";
import { peutAjouterFavori } from "@/src/domain/favoris";
import { prisma } from "@/src/lib/prisma";
import { participationAutorisee } from "@/src/lib/participation";

export async function ajouterFavori(formData: FormData) {
  const acteur = await autoriser("participer");
  if (!acteur) {
    return { ok: false as const, message: "Connecte-toi." };
  }
  const pointId = String(formData.get("pointId") ?? "");
  const resultat = await prisma.$transaction(async (tx) => {
    if (!await participationAutorisee(tx, [acteur.id])) {
      return { ok: false as const, message: "Compte non autorisé." };
    }

    const deja = await tx.favoriLieu.findMany({
    where: { userId: acteur.id },
    select: { pointId: true },
  });
  const test = peutAjouterFavori(
    deja.map((f) => f.pointId),
    pointId,
  );
  if (!test.ok) return test;
  await tx.favoriLieu.create({
    data: { userId: acteur.id, pointId },
  });
    return { ok: true as const };
  });

  if (resultat.ok) revalidatePath("/favoris");
  return resultat;
}

export async function retirerFavori(pointId: string) {
  const acteur = await autoriser("participer");
  if (!acteur) {
    return { ok: false as const, message: "Connecte-toi." };
  }
  const retire = await prisma.$transaction(async (tx) => {
    if (!await participationAutorisee(tx, [acteur.id])) {
      return false;
    }

    await tx.favoriLieu.deleteMany({
      where: { userId: acteur.id, pointId },
    });

    return true;
  });

  if (!retire) {
    return { ok: false as const, message: "Compte non autorisé." };
  }
  revalidatePath("/favoris");
  return { ok: true as const };
}

"use server";

import { revalidatePath } from "next/cache";
import { autoriser } from "@/src/lib/autorisation";
import { peutAjouterFavori } from "@/src/domain/favoris";
import { prisma } from "@/src/lib/prisma";

export async function ajouterFavori(formData: FormData) {
  const acteur = await autoriser("participer");
  if (!acteur) {
    return { ok: false as const, message: "Connecte-toi." };
  }
  const pointId = String(formData.get("pointId") ?? "");
  const deja = await prisma.favoriLieu.findMany({
    where: { userId: acteur.id },
    select: { pointId: true },
  });
  const test = peutAjouterFavori(
    deja.map((f) => f.pointId),
    pointId,
  );
  if (!test.ok) return test;
  await prisma.favoriLieu.create({
    data: { userId: acteur.id, pointId },
  });
  revalidatePath("/favoris");
  return { ok: true as const };
}

export async function retirerFavori(pointId: string) {
  const acteur = await autoriser("participer");
  if (!acteur) {
    return { ok: false as const, message: "Connecte-toi." };
  }
  await prisma.favoriLieu.deleteMany({
    where: { userId: acteur.id, pointId },
  });
  revalidatePath("/favoris");
  return { ok: true as const };
}

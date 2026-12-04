"use server";

import { revalidatePath } from "next/cache";
import { autoriser } from "@/src/lib/autorisation";
import { modererAnnonce } from "@/src/lib/moderation";

async function changerVisibilite(
  id: string,
  masquer: boolean,
  motif: string,
) {
  const acteur = await autoriser("moderer");

  if (!acteur) {
    return { ok: false as const, message: "Acces refuse." };
  }

  const resultat = await modererAnnonce(
    acteur.id,
    id,
    masquer,
    motif,
  );

  if (resultat.ok) {
    revalidatePath("/");
    revalidatePath(`/annonce/${id}`);
    revalidatePath("/admin");
  }

  return resultat;
}

export async function masquerAnnonce(
  id: string,
  motif: string,
) {
  return changerVisibilite(id, true, motif);
}

export async function restaurerAnnonce(
  id: string,
  motif: string,
) {
  return changerVisibilite(id, false, motif);
}

"use server";

import { revalidatePath } from "next/cache";
import { acteurActuel } from "@/src/lib/autorisation";
import { administrerCompte } from "@/src/lib/administration";
import type { RoleUtilisateur } from "@/src/domain/rbac";

export async function modifierRole(
  cibleId: string,
  role: RoleUtilisateur,
  motif: string,
) {
  const acteur = await acteurActuel();

  if (!acteur) {
    return { ok: false as const, message: "Acces refuse." };
  }

  const resultat = await administrerCompte(
    acteur.id,
    cibleId,
    { action: "ROLE", role },
    motif,
  );

  if (resultat.ok) revalidatePath("/admin");

  return resultat;
}

export async function suspendreCompte(
  cibleId: string,
  motif: string,
) {
  const acteur = await acteurActuel();

  if (!acteur) {
    return { ok: false as const, message: "Acces refuse." };
  }

  const resultat = await administrerCompte(
    acteur.id,
    cibleId,
    { action: "SUSPENSION" },
    motif,
  );

  if (resultat.ok) revalidatePath("/admin");

  return resultat;
}

export async function reactiverCompte(
  cibleId: string,
  motif: string,
) {
  const acteur = await acteurActuel();

  if (!acteur) {
    return { ok: false as const, message: "Acces refuse." };
  }

  const resultat = await administrerCompte(
    acteur.id,
    cibleId,
    { action: "REACTIVATION" },
    motif,
  );

  if (resultat.ok) revalidatePath("/admin");

  return resultat;
}

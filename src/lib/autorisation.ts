import { auth } from "@/auth";
import { prisma } from "@/src/lib/prisma";
import {
  aPermission,
  type Acteur,
  type Permission,
} from "@/src/domain/rbac";

export async function acteurActuel(): Promise<Acteur | null> {
  const session = await auth();
  const id = session?.user?.id;

  if (!id) return null;

  return prisma.user.findUnique({
    where: { id },
    select: {
      id: true,
      role: true,
      statutCompte: true,
    },
  });
}

export async function autoriser(
  permission: Permission,
): Promise<Acteur | null> {
  const acteur = await acteurActuel();

  if (!acteur || !aPermission(acteur, permission)) {
    return null;
  }

  return acteur;
}

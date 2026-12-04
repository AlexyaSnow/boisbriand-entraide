import type { Prisma } from "@prisma/client";
import { aPermission } from "@/src/domain/rbac";
import { verrouillerUtilisateurs } from "@/src/lib/verrou-utilisateurs";

export async function participationAutorisee(
  tx: Prisma.TransactionClient,
  ids: string[],
): Promise<boolean> {
  await verrouillerUtilisateurs(tx, ids);

  for (const id of [...new Set(ids)]) {
    const acteur = await tx.user.findUnique({
      where: { id },
      select: {
        id: true,
        role: true,
        statutCompte: true,
      },
    });

    if (!aPermission(acteur, "participer")) return false;
  }

  return true;
}

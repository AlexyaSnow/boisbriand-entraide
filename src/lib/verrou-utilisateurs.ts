import type { Prisma } from "@prisma/client";

export async function verrouillerUtilisateurs(
  tx: Prisma.TransactionClient,
  ids: string[],
): Promise<void> {
  for (const id of [...new Set(ids)].sort()) {
    await tx.$queryRaw`
      SELECT "id"
      FROM "User"
      WHERE "id" = ${id}
      FOR UPDATE
    `;
  }
}

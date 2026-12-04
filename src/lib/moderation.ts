import { verrouillerUtilisateurs } from "@/src/lib/verrou-utilisateurs";
import { Prisma } from "@prisma/client";
import { prisma } from "@/src/lib/prisma";
import { aPermission } from "@/src/domain/rbac";

export async function modererAnnonce(
  acteurId: string,
  annonceId: string,
  masquer: boolean,
  motifBrut: string,
) {
  if (
    typeof acteurId !== "string" ||
    typeof annonceId !== "string" ||
    typeof masquer !== "boolean" ||
    typeof motifBrut !== "string"
  ) {
    return { ok: false as const, message: "Demande invalide." };
  }

  const motif = motifBrut.trim();

  if (
    !acteurId ||
    !annonceId ||
    motif.length < 5 ||
    motif.length > 500
  ) {
    return { ok: false as const, message: "Demande invalide." };
  }

  try {
    return await prisma.$transaction(async (tx) => {
      await verrouillerUtilisateurs(tx, [acteurId]);

      const acteur = await tx.user.findUnique({
        where: { id: acteurId },
        select: {
          id: true,
          role: true,
          statutCompte: true,
        },
      });

      if (!aPermission(acteur, "moderer")) {
        return {
          ok: false as const,
          message: "Acces refuse.",
        };
      }

      const annonce = await tx.annonce.findUnique({
        where: { id: annonceId },
        select: {
          id: true,
          masquee: true,
          statut: true,
        },
      });

      if (!annonce || annonce.masquee === masquer) {
        return {
          ok: false as const,
          message: "Operation indisponible.",
        };
      }

      await tx.annonce.update({
        where: { id: annonceId },
        data: { masquee: masquer },
      });

      await tx.auditAdministratif.create({
        data: {
          acteurId,
          cibleId: annonceId,
          action: masquer
            ? "ANNONCE_MASQUAGE"
            : "ANNONCE_RESTAURATION",
          motif,
          avant: {
            masquee: annonce.masquee,
            statut: annonce.statut,
          },
          apres: {
            masquee: masquer,
            statut: annonce.statut,
          },
        },
      });

      return { ok: true as const };

    }, {
      isolationLevel:
        Prisma.TransactionIsolationLevel.Serializable,
    });

  } catch (erreur) {
    if (
      erreur instanceof Prisma.PrismaClientKnownRequestError &&
      erreur.code === "P2034"
    ) {
      return {
        ok: false as const,
        message: "Conflit concurrent. Reessaie.",
      };
    }

    throw erreur;
  }
}

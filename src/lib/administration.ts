import { verrouillerUtilisateurs } from "@/src/lib/verrou-utilisateurs";
import { Prisma } from "@prisma/client";
import { prisma } from "@/src/lib/prisma";
import {
  peutModifierRole,
  peutSuspendre,
  peutReactiver,
  ROLES,
  type RoleUtilisateur,
} from "@/src/domain/rbac";

type Commande =
  | { action: "ROLE"; role: RoleUtilisateur }
  | { action: "SUSPENSION" }
  | { action: "REACTIVATION" };

export async function administrerCompte(
  acteurId: string,
  cibleId: string,
  commande: Commande,
  motifBrut: string,
) {
  if (
    typeof acteurId !== "string" ||
    typeof cibleId !== "string" ||
    typeof motifBrut !== "string" ||
    !commande ||
    typeof commande !== "object"
  ) {
    return { ok: false as const, message: "Demande invalide." };
  }

  const motif = motifBrut.trim();

  if (
    !acteurId ||
    !cibleId ||
    acteurId === cibleId ||
    motif.length < 5 ||
    motif.length > 500
  ) {
    return { ok: false as const, message: "Demande invalide." };
  }

  if (
    !["ROLE", "SUSPENSION", "REACTIVATION"]
      .includes(commande.action)
  ) {
    return { ok: false as const, message: "Action invalide." };
  }

  if (
    commande.action === "ROLE" &&
    !ROLES.includes(commande.role)
  ) {
    return { ok: false as const, message: "Role invalide." };
  }

  try {
    return await prisma.$transaction(async (tx) => {
      await verrouillerUtilisateurs(tx, [acteurId, cibleId]);

      const select = {
        id: true,
        role: true,
        statutCompte: true,
      } as const;

      const acteur = await tx.user.findUnique({
        where: { id: acteurId },
        select,
      });

      const cible = await tx.user.findUnique({
        where: { id: cibleId },
        select,
      });

      if (!acteur || !cible) {
        return {
          ok: false as const,
          message: "Operation non autorisee.",
        };
      }

      let data: Prisma.UserUpdateInput;

      switch (commande.action) {
        case "ROLE":
          if (!peutModifierRole(acteur, cible, commande.role)) {
            return {
              ok: false as const,
              message: "Operation non autorisee.",
            };
          }
          data = { role: commande.role };
          break;

        case "SUSPENSION":
          if (!peutSuspendre(acteur, cible)) {
            return {
              ok: false as const,
              message: "Operation non autorisee.",
            };
          }
          data = { statutCompte: "SUSPENDU" };
          break;

        case "REACTIVATION":
          if (!peutReactiver(acteur, cible)) {
            return {
              ok: false as const,
              message: "Operation non autorisee.",
            };
          }
          data = { statutCompte: "ACTIF" };
          break;

        default:
          return {
            ok: false as const,
            message: "Action invalide.",
          };
      }

      const apres = await tx.user.update({
        where: { id: cibleId },
        data,
        select,
      });

      await tx.session.deleteMany({
        where: { userId: cibleId },
      });

      await tx.auditAdministratif.create({
        data: {
          acteurId,
          cibleId,
          action: commande.action,
          motif,
          avant: {
            role: cible.role,
            statutCompte: cible.statutCompte,
          },
          apres: {
            role: apres.role,
            statutCompte: apres.statutCompte,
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

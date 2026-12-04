import { describe, expect, it } from "vitest";

import {
  ROLES,
  PERMISSIONS,
  aPermission,
  peutModifierRole,
  peutSuspendre,
  type Acteur,
  type RoleUtilisateur,
  type Permission,
} from "../src/domain/rbac";

function compte(
  role: RoleUtilisateur,
  id = "acteur",
): Acteur {
  return { id, role, statutCompte: "ACTIF" };
}

const attendues: Record<RoleUtilisateur, Permission[]> = {
  MEMBRE: ["participer"],
  INTERVENANT: ["participer", "moderer", "statistiques"],
  ADMIN: [
    "participer", "moderer", "statistiques",
    "suspendre", "nommerIntervenant",
  ],
  SUPER_ADMIN: [...PERMISSIONS],
};

describe("RBAC — matrice des permissions", () => {
  for (const role of ROLES) {
    for (const permission of PERMISSIONS) {
      it(`${role} / ${permission}`, () => {
        expect(aPermission(compte(role), permission))
          .toBe(attendues[role].includes(permission));
      });

      it(`${role} suspendu / ${permission}`, () => {
        expect(aPermission({
          ...compte(role),
          statutCompte: "SUSPENDU",
        }, permission)).toBe(false);
      });
    }
  }

  for (const permission of PERMISSIONS) {
    it(`anonyme / ${permission}`, () => {
      expect(aPermission(null, permission)).toBe(false);
    });
  }
});

describe("RBAC — transitions de roles", () => {
  for (const role of ROLES) {
    for (const cible of ROLES) {
      for (const nouveau of ROLES) {
        it(`${role} : ${cible} vers ${nouveau}`, () => {
          const autorise =
            cible !== nouveau &&
            (
              (role === "ADMIN" &&
                ["MEMBRE", "INTERVENANT"].includes(cible) &&
                ["MEMBRE", "INTERVENANT"].includes(nouveau))
              ||
              (role === "SUPER_ADMIN" &&
                cible !== "SUPER_ADMIN" &&
                nouveau !== "SUPER_ADMIN")
            );

          expect(peutModifierRole(
            compte(role),
            compte(cible, "cible"),
            nouveau,
          )).toBe(autorise);
        });
      }
    }

    it(`${role} : auto-promotion interdite`, () => {
      expect(peutModifierRole(
        compte(role),
        compte(role),
        "SUPER_ADMIN",
      )).toBe(false);
    });
  }

  it("refuse un acteur suspendu", () => {
    expect(peutModifierRole(
      {
        ...compte("SUPER_ADMIN"),
        statutCompte: "SUSPENDU",
      },
      compte("MEMBRE", "cible"),
      "ADMIN",
    )).toBe(false);
  });

  it("refuse une cible suspendue", () => {
    expect(peutModifierRole(
      compte("SUPER_ADMIN"),
      {
        ...compte("MEMBRE", "cible"),
        statutCompte: "SUSPENDU",
      },
      "ADMIN",
    )).toBe(false);
  });
});

describe("RBAC — suspension", () => {
  for (const role of ROLES) {
    for (const cible of ROLES) {
      it(`${role} suspend ${cible}`, () => {
        expect(peutSuspendre(
          compte(role),
          compte(cible, "cible"),
        )).toBe(
          ["ADMIN", "SUPER_ADMIN"].includes(role) &&
          cible === "MEMBRE",
        );
      });
    }
  }

  it("refuse un acteur anonyme", () => {
    expect(peutSuspendre(null, compte("MEMBRE"))).toBe(false);
  });

  it("refuse une suspension par un admin suspendu", () => {
    expect(peutSuspendre(
      {
        ...compte("ADMIN"),
        statutCompte: "SUSPENDU",
      },
      compte("MEMBRE", "cible"),
    )).toBe(false);
  });
});

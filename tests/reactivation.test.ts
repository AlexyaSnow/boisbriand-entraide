import { describe, expect, it } from "vitest";

import {
  ROLES,
  peutReactiver,
  type Acteur,
} from "../src/domain/rbac";

describe("Reactivation RBAC", () => {
  for (const role of ROLES) {
    for (const cibleRole of ROLES) {
      it(`${role} reactive ${cibleRole}`, () => {
        const acteur: Acteur = {
          id: "acteur",
          role,
          statutCompte: "ACTIF",
        };

        const cible: Acteur = {
          id: "cible",
          role: cibleRole,
          statutCompte: "SUSPENDU",
        };

        expect(peutReactiver(acteur, cible)).toBe(
          ["ADMIN", "SUPER_ADMIN"].includes(role) &&
          cibleRole === "MEMBRE",
        );
      });
    }
  }

  it("refuse un acteur suspendu", () => {
    expect(peutReactiver({
      id: "admin",
      role: "ADMIN",
      statutCompte: "SUSPENDU",
    }, {
      id: "membre",
      role: "MEMBRE",
      statutCompte: "SUSPENDU",
    })).toBe(false);
  });

  it("refuse un acteur anonyme", () => {
    expect(peutReactiver(null, {
      id: "membre",
      role: "MEMBRE",
      statutCompte: "SUSPENDU",
    })).toBe(false);
  });

  it("refuse un compte deja actif", () => {
    expect(peutReactiver({
      id: "admin",
      role: "ADMIN",
      statutCompte: "ACTIF",
    }, {
      id: "membre",
      role: "MEMBRE",
      statutCompte: "ACTIF",
    })).toBe(false);
  });
});

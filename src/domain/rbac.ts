export const ROLES = [
  "MEMBRE",
  "INTERVENANT",
  "ADMIN",
  "SUPER_ADMIN",
] as const;

export type RoleUtilisateur = typeof ROLES[number];

export type StatutCompte = "ACTIF" | "SUSPENDU";

export type Acteur = {
  id: string;
  role: RoleUtilisateur;
  statutCompte: StatutCompte;
};

export const PERMISSIONS = [
  "participer",
  "moderer",
  "statistiques",
  "suspendre",
  "nommerIntervenant",
  "nommerAdmin",
  "configuration",
] as const;

export type Permission = typeof PERMISSIONS[number];

const politique: Record<RoleUtilisateur, readonly Permission[]> = {
  MEMBRE: [
    "participer",
  ],
  INTERVENANT: [
    "participer",
    "moderer",
    "statistiques",
  ],
  ADMIN: [
    "participer",
    "moderer",
    "statistiques",
    "suspendre",
    "nommerIntervenant",
  ],
  SUPER_ADMIN: [
    ...PERMISSIONS,
  ],
};

const niveau: Record<RoleUtilisateur, number> = {
  MEMBRE: 1,
  INTERVENANT: 2,
  ADMIN: 3,
  SUPER_ADMIN: 4,
};

export function aPermission(
  acteur: Acteur | null | undefined,
  permission: Permission,
): boolean {
  if (!acteur || acteur.statutCompte !== "ACTIF") {
    return false;
  }

  if (!ROLES.includes(acteur.role)) {
    return false;
  }

  return politique[acteur.role].includes(permission);
}

export function peutModifierRole(
  acteur: Acteur | null,
  cible: Acteur,
  nouveauRole: RoleUtilisateur,
): boolean {
  if (!acteur || acteur.id === cible.id) return false;

  if (!ROLES.includes(acteur.role)) return false;
  if (!ROLES.includes(cible.role)) return false;
  if (!ROLES.includes(nouveauRole)) return false;

  if (cible.statutCompte !== "ACTIF") return false;

  if (niveau[cible.role] >= niveau[acteur.role]) return false;
  if (niveau[nouveauRole] >= niveau[acteur.role]) return false;

  if (cible.role === nouveauRole) return false;

  if (cible.role === "ADMIN" || nouveauRole === "ADMIN") {
    return aPermission(acteur, "nommerAdmin");
  }

  return aPermission(acteur, "nommerIntervenant");
}

export function peutSuspendre(
  acteur: Acteur | null,
  cible: Acteur,
): boolean {
  if (!acteur || acteur.id === cible.id) return false;

  return (
    aPermission(acteur, "suspendre") &&
    cible.role === "MEMBRE" &&
    cible.statutCompte === "ACTIF"
  );
}

export function peutReactiver(
  acteur: Acteur | null,
  cible: Acteur,
): boolean {
  if (!acteur || acteur.id === cible.id) return false;

  return (
    aPermission(acteur, "suspendre") &&
    cible.role === "MEMBRE" &&
    cible.statutCompte === "SUSPENDU"
  );
}

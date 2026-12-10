import Supervision from "./Supervision";
import Link from "next/link";
import { notFound } from "next/navigation";
import { autoriser } from "@/src/lib/autorisation";
import { prisma } from "@/src/lib/prisma";
import { aPermission } from "@/src/domain/rbac";
import {
  modifierRole,
  suspendreCompte,
  reactiverCompte,
} from "@/src/actions/administration";
import {
  masquerAnnonce,
  restaurerAnnonce,
} from "@/src/actions/moderation";
import {
  peutModifierRole,
  peutSuspendre,
  peutReactiver,
  ROLES,
} from "@/src/domain/rbac";
import styles from "./admin.module.css";

const TAILLE = 20;

type Parametres = {
  section?: string;
  q?: string;
  page?: string;
};

function url(
  section: string,
  q = "",
  page = 1,
) {
  const params = new URLSearchParams({ section });

  if (q) params.set("q", q);
  if (page > 1) params.set("page", String(page));

  return `/admin?${params}`;
}

function Pagination({
  section,
  q,
  page,
  total,
}: {
  section: string;
  q: string;
  page: number;
  total: number;
}) {
  const pages = Math.max(1, Math.ceil(total / TAILLE));

  return (
    <nav
      className={styles.pagination}
      aria-label="Pagination administrative"
    >
      {page > 1 && (
        <Link href={url(section, q, page - 1)}>
          Précédent
        </Link>
      )}

      <span>
        Page {page} / {pages} — {total} résultats
      </span>

      {page < pages && (
        <Link href={url(section, q, page + 1)}>
          Suivant
        </Link>
      )}
    </nav>
  );
}

export default async function AdminPage({
  searchParams,
}: {
  searchParams: Promise<Parametres>;
}) {
  const acteur = await autoriser("statistiques");

  if (!acteur) notFound();

  const params = await searchParams;

  const gestionMembres = aPermission(acteur, "suspendre");
  const moderation = aPermission(acteur, "moderer");

  // Le journal global est reserve au super administrateur.
  const audit = aPermission(acteur, "configuration");

  const sections = [
    { id: "vue", nom: "Vue générale" },
    ...(gestionMembres
      ? [{ id: "membres", nom: "Membres" }]
      : []),
    ...(moderation
      ? [{ id: "annonces", nom: "Annonces" }]
      : []),
    ...(audit
      ? [{ id: "audit", nom: "Audit" }, { id: "supervision", nom: "Supervision" }]
      : []),
  ];

  const section = typeof params.section === "string"
    ? params.section
    : "vue";

  if (!sections.some(s => s.id === section)) {
    notFound();
  }

  const q = typeof params.q === "string"
    ? params.q.trim().slice(0, 100)
    : "";

  const numero = Number(params.page);

  const pageDemandee = Number.isSafeInteger(numero)
    ? Math.max(1, Math.min(numero, 10000))
    : 1;

  return (
    <>
      <nav
        className={styles.navigation}
        aria-label="Navigation administrative"
      >
        {sections.map(s => (
          <Link
            key={s.id}
            href={url(s.id)}
            aria-current={section === s.id ? "page" : undefined}
          >
            {s.nom}
          </Link>
        ))}
      </nav>

      {section === "vue" && <VueGenerale audit={audit} />}

      {section === "membres" && (
        <Membres
          acteur={acteur}
          q={q}
          pageDemandee={pageDemandee}
        />
      )}

      {section === "annonces" && (
        <Annonces q={q} pageDemandee={pageDemandee} />
      )}

      {section === "supervision" && audit && <Supervision page={pageDemandee} severity={q || "TOUS"} />}
{section === "audit" && (
        <Journal pageDemandee={pageDemandee} />
      )}
    </>
  );
}

async function VueGenerale({ audit }: { audit: boolean }) {
  const [
    membres,
    visibles,
    masquees,
    termines,
  ] = await Promise.all([
    prisma.user.count({
      where: { statutCompte: "ACTIF" },
    }),
    prisma.annonce.count({
      where: { masquee: false, statut: "ouverte" },
    }),
    prisma.annonce.count({
      where: { masquee: true },
    }),
    prisma.echange.count({
      where: { statut: "remis" },
    }),
  ]);

  const indicateurs = [
    ["Membres actifs", membres],
    ["Annonces ouvertes visibles", visibles],
    ["Annonces masquées", masquees],
    ["Échanges terminés", termines],
  ] as const;

  return (
    <>
      <h2>Vue générale</h2>

      <div className={styles.indicateurs}>
        {indicateurs.map(([nom, valeur]) => (
          <article key={nom} className={styles.carte}>
            <p>{nom}</p>
            <strong>{valeur}</strong>
          </article>
        ))}
      </div>

      {audit && <Journal pageDemandee={1} recent />}
    </>
  );
}

function Recherche({
  section,
  q,
  label,
}: {
  section: string;
  q: string;
  label: string;
}) {
  return (
    <form action="/admin" className={styles.recherche}>
      <input type="hidden" name="section" value={section} />

      <label htmlFor="admin-recherche">{label}</label>

      <input
        id="admin-recherche"
        name="q"
        defaultValue={q}
        maxLength={100}
        type="search"
      />

      <button type="submit">Rechercher</button>

      {q && <Link href={url(section)}>Effacer</Link>}
    </form>
  );
}

type Acteur = NonNullable<
  Awaited<ReturnType<typeof autoriser>>
>;

async function Membres({
  acteur,
  q,
  pageDemandee,
}: {
  acteur: Acteur;
  q: string;
  pageDemandee: number;
}) {
  const recherche = q.replace(/[\\%_]/g, "\\$&");

  const where = q
    ? {
        OR: [
          {
            name: {
              contains: recherche,
              mode: "insensitive" as const,
            },
          },
          {
            email: {
              contains: recherche,
              mode: "insensitive" as const,
            },
          },
        ],
      }
    : {};

  const total = await prisma.user.count({ where });

  const page = Math.min(
    pageDemandee,
    Math.max(1, Math.ceil(total / TAILLE)),
  );

  const membres = await prisma.user.findMany({
    where,
    select: {
      id: true,
      name: true,
      email: true,
      role: true,
      statutCompte: true,
    },
    orderBy: [{ name: "asc" }, { id: "asc" }],
    skip: (page - 1) * TAILLE,
    take: TAILLE,
  });

  return (
    <>
      <h2>Gestion des membres</h2>

      <Recherche
        section="membres"
        q={q}
        label="Rechercher un membre"
      />

      <div className={styles.liste}>
        {membres.map(membre => {
          const roles = ROLES.filter(
            role => peutModifierRole(acteur, membre, role),
          );

          const suspension = peutSuspendre(acteur, membre);
          const reactivation = peutReactiver(acteur, membre);

          return (
            <article key={membre.id} className={styles.carte}>
              <h3>{membre.name || "Membre"}</h3>
              <p>{membre.email || "Courriel non renseigné"}</p>
              <p>{membre.role} — {membre.statutCompte}</p>

              {roles.length > 0 && (
                <details>
                  <summary>Modifier le rôle</summary>

                  <form action={async form => {
                    "use server";

                    const role = ROLES.find(
                      r => r === form.get("role"),
                    );

                    if (!role) throw new Error("Role invalide");

                    const resultat = await modifierRole(
                      membre.id,
                      role,
                      String(form.get("motif") || ""),
                    );

                    if (!resultat.ok) {
                      throw new Error("Modification refusée");
                    }
                  }}>
                    <label>
                      Nouveau rôle
                      <select name="role" required>
                        {roles.map(role => (
                          <option key={role}>{role}</option>
                        ))}
                      </select>
                    </label>

                    <Motif />

                    <button type="submit">
                      Confirmer le changement
                    </button>
                  </form>
                </details>
              )}

              {(suspension || reactivation) && (
                <details>
                  <summary>
                    {suspension
                      ? "Suspendre le compte"
                      : "Réactiver le compte"}
                  </summary>

                  <form action={async form => {
                    "use server";

                    const motif = String(form.get("motif") || "");

                    const resultat = suspension
                      ? await suspendreCompte(membre.id, motif)
                      : await reactiverCompte(membre.id, motif);

                    if (!resultat.ok) {
                      throw new Error("Opération refusée");
                    }
                  }}>
                    <Motif />

                    <button type="submit">
                      Confirmer
                    </button>
                  </form>
                </details>
              )}
            </article>
          );
        })}

        {!membres.length && <p>Aucun membre trouvé.</p>}
      </div>

      <Pagination
        section="membres"
        q={q}
        page={page}
        total={total}
      />
    </>
  );
}

function Motif() {
  return (
    <label>
      Motif obligatoire
      <textarea
        name="motif"
        required
        minLength={5}
        maxLength={500}
        rows={3}
      />
    </label>
  );
}

async function Annonces({
  q,
  pageDemandee,
}: {
  q: string;
  pageDemandee: number;
}) {
  const where = q
    ? {
        titre: {
          contains: q.replace(/[\\%_]/g, "\\$&"),
          mode: "insensitive" as const,
        },
      }
    : {};

  const total = await prisma.annonce.count({ where });

  const page = Math.min(
    pageDemandee,
    Math.max(1, Math.ceil(total / TAILLE)),
  );

  const annonces = await prisma.annonce.findMany({
    where,
    select: {
      id: true,
      titre: true,
      type: true,
      statut: true,
      masquee: true,
    },
    orderBy: [{ createdAt: "desc" }, { id: "desc" }],
    skip: (page - 1) * TAILLE,
    take: TAILLE,
  });

  return (
    <>
      <h2>Modération des annonces</h2>

      <Recherche
        section="annonces"
        q={q}
        label="Rechercher une annonce"
      />

      <div className={styles.liste}>
        {annonces.map(annonce => (
          <article key={annonce.id} className={styles.carte}>
            <h3>{annonce.titre}</h3>
            <p>{annonce.type} — {annonce.statut}</p>

            <p>
              {annonce.masquee ? "Masquée" : "Visible"}
            </p>

            <details>
              <summary>
                {annonce.masquee ? "Restaurer" : "Masquer"}
              </summary>

              <form action={async form => {
                "use server";

                const motif = String(form.get("motif") || "");

                const resultat = annonce.masquee
                  ? await restaurerAnnonce(annonce.id, motif)
                  : await masquerAnnonce(annonce.id, motif);

                if (!resultat.ok) {
                  throw new Error("Modération refusée");
                }
              }}>
                <Motif />

                <button type="submit">
                  Confirmer
                </button>
              </form>
            </details>
          </article>
        ))}

        {!annonces.length && <p>Aucune annonce trouvée.</p>}
      </div>

      <Pagination
        section="annonces"
        q={q}
        page={page}
        total={total}
      />
    </>
  );
}

async function Journal({
  pageDemandee,
  recent = false,
}: {
  pageDemandee: number;
  recent?: boolean;
}) {
  const acteur = await autoriser("configuration");

  if (!acteur) notFound();

  const total = await prisma.auditAdministratif.count();

  const page = Math.min(
    pageDemandee,
    Math.max(1, Math.ceil(total / TAILLE)),
  );

  const evenements = await prisma.auditAdministratif.findMany({
    orderBy: [{ createdAt: "desc" }, { id: "desc" }],
    skip: recent ? 0 : (page - 1) * TAILLE,
    take: recent ? 5 : TAILLE,
  });

  return (
    <>
      <h2>
        {recent
          ? "Activité administrative récente"
          : "Journal administratif"}
      </h2>

      <div className={styles.liste}>
        {evenements.map(e => (
          <article key={e.id} className={styles.carte}>
            <h3>{e.action}</h3>

            <time dateTime={e.createdAt.toISOString()}>
              {e.createdAt.toLocaleString("fr-CA", {
                timeZone: "America/Toronto",
              })}
            </time>

            <p>Motif : {e.motif}</p>

            <details>
              <summary>Détails de l'intervention</summary>
              <p>Acteur : {e.acteurId}</p>
              <p>Cible : {e.cibleId}</p>
              <pre>{JSON.stringify({
                avant: e.avant,
                apres: e.apres,
              }, null, 2)}</pre>
            </details>
          </article>
        ))}

        {!evenements.length && <p>Aucune intervention.</p>}
      </div>

      {!recent && (
        <Pagination
          section="audit"
          q=""
          page={page}
          total={total}
        />
      )}
    </>
  );
}

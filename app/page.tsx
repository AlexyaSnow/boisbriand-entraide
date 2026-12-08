import RechercheAnnonces from "../src/ui/RechercheAnnonces";
import PaginationAnnonces from "../src/ui/PaginationAnnonces";
import {
  normaliserRecherche,
  construireRequete,
  TAILLE_PAGE,
  PAGE_MAX,
  type ParametresRecherche,
} from "../src/domain/recherche";

import Link from "next/link";
import { autoriser } from "@/src/lib/autorisation";
import { POINTS_AUTORISES } from "@/src/domain/points";
import { nombreFamillesAidees, nombrePaniersNoel } from "@/src/domain/echange";
import { ListePoints } from "@/src/ui/ListePoints";
import { Vignette } from "@/src/ui/Vignette";
import { prisma } from "@/src/lib/prisma";
import { langueActuelle } from "@/src/i18n/langue";
import { t } from "@/src/i18n/textes";
import { ObjectifNoel } from "@/src/ui/ObjectifNoel";

export const dynamic = "force-dynamic";

function libelleCategorie(
  categorie: string,
  i: ReturnType<typeof t>,
): string {
  if (categorie === "vetement") return i.vetement;
  if (categorie === "denree") return i.denree;
  if (categorie === "enfant") return i.enfant;
  if (categorie === "panier") return i.panier;
  return i.autre;
}

export default async function Accueil({
  searchParams,
}: {
  searchParams: Promise<ParametresRecherche>;
}) {
  const recherche = normaliserRecherche(await searchParams);
  let totalAnnonces = 0;
  let nombrePages = 1;
  let erreurRecherche = false;

  const [langue, acteur] = await Promise.all([
    langueActuelle(),
    autoriser("participer"),
  ]);
  const i = t(langue);

  const [
    { famillesAidees, paniersNoel },
    annonces,
    conversations,
  ] = await Promise.all([
    (async () => {
      let famillesAidees = 0;
      let paniersNoel = 0;
      try {
        const remis = await prisma.echange.findMany({
          where: {
            statut: "remis",
            annonce: { masquee: false },
          },
          select: { statut: true, annonce: { select: { categorie: true } } },
        });
        famillesAidees = nombreFamillesAidees(remis.map((e) => e.statut));
        paniersNoel = nombrePaniersNoel(
          remis.map((e) => ({ statut: e.statut, categorie: e.annonce.categorie })),
        );
      } catch {
        famillesAidees = 0;
        paniersNoel = 0;
      }
      return { famillesAidees, paniersNoel };
    })(),
    (async () => {
      let annonces: {
        id: string;
        type: string;
        titre: string;
        categorie: string;
        photoUrl: string | null;
      }[] = [];
      try {
        const requete = construireRequete(recherche);

        totalAnnonces = await prisma.annonce.count({
          where: requete.where,
        });

        nombrePages = Math.min(
          PAGE_MAX,
          Math.max(1, Math.ceil(totalAnnonces / TAILLE_PAGE)),
        );

        recherche.page = Math.min(recherche.page, nombrePages);

        annonces = await prisma.annonce.findMany({
          ...construireRequete(recherche),
          select: {
            id: true,
            type: true,
            titre: true,
            categorie: true,
            photoUrl: true,
          },
        });
      } catch {
        annonces = [];
        erreurRecherche = true;
      }
      return annonces;
    })(),
    (async () => {
      let conversations: {
        jeton: string;
        titre: string;
        dernier: string;
        photoUrl: string | null;
      }[] = [];
      if (acteur?.id) {
        try {
          const rows = await prisma.echange.findMany({
            where: {
              OR: [
                { offrantId: acteur.id },
                { demandeurId: acteur.id },
              ],
            },
            include: {
              annonce: true,
              messages: { orderBy: { createdAt: "desc" }, take: 1 },
            },
            orderBy: { createdAt: "desc" },
            take: 4,
          });
          conversations = rows.map((e) => ({
            jeton: e.jeton,
            titre: e.annonce.titre,
            dernier: e.messages[0]?.texte ?? i.aucunMessage,
            photoUrl: e.annonce.photoUrl,
          }));
        } catch {
          conversations = [];
        }
      }
      return conversations;
    })(),
  ]);

  return (
    <main className="nordic-home">
      <section className="hero nordic-hero">
        <div>
          <h1>{i.titre}</h1>
          <p className="lede">{i.lede}</p>
          <p className="lede">{i.lede2}</p>
          <p className="phrase">{i.phrase}</p>
          <div className="actions">
            <Link className="btn btn-primary" href="/offre">
              {i.btnOffre}
            </Link>
            <Link className="btn btn-ghost" href="/besoin">
              {i.btnBesoin}
            </Link>
          </div>

        </div>
      </section>

      <nav className="nordic-categories"
        aria-label={i.categorie}>
        {[
          ["vetement", i.vetement, "♧"],
          ["denree", i.denree, "◉"],
          ["enfant", i.enfant, "☆"],
          ["panier", i.panier, "◇"],
          ["autre", i.autre, "⊞"],
        ].map(([categorie, label, symbole]) => (
          <Link key={categorie}
            href={`/?categorie=${categorie}#annonces`}>
            <span aria-hidden="true">{symbole}</span>
            {label}
          </Link>
        ))}
      </nav>

      <div className="nordic-dashboard">
        <div className="nordic-content">

      {acteur ? (
        <>
          <div className="bloc-titre">
            <h2>{i.tesMessages}</h2>
            <Link href="/mes-echanges">{i.tousMessages}</Link>
          </div>
          {conversations.length === 0 ? (
            <p className="hint">{i.aucuneConversation}</p>
          ) : (
            <ul className="cartes">
              {conversations.map((c) => (
                <li key={c.jeton}>
                  <Link className="carte" href={`/echange/${c.jeton}`}>
                    <Vignette src={c.photoUrl} />
                    <div>
                      <span className="nom">{c.titre}</span>
                      <span className="meta">{c.dernier}</span>
                    </div>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </>
      ) : null}

      <h2 id="annonces">{i.annonces}</h2>

      <RechercheAnnonces recherche={recherche} i={i} />

      {!erreurRecherche && (
        <p className="hint">
          {totalAnnonces} {i.rechercheResultats}
        </p>
      )}
      {annonces.length === 0 ? (
        <p className="hint">
          {erreurRecherche
            ? i.rechercheErreur
            : i.rechercheVide}
        </p>
      ) : (
        <ul className="grille">
          {annonces.map((a) => (
            <li key={a.id}>
              <Link className="tuile" href={`/annonce/${a.id}`}>
                <Vignette src={a.photoUrl} />
                <div className="tuile-texte">
                  <span className={`badge ${a.type === "besoin" ? "besoin" : ""}`}>
                    {a.type === "offre" ? i.offre : i.besoinLabel}
                  </span>
                  <span className="nom">{a.titre}</span>
                  <span className="meta">{libelleCategorie(a.categorie, i)}</span>
                </div>
              </Link>
            </li>
          ))}
        </ul>
      )}

      {!erreurRecherche && (
        <PaginationAnnonces
          recherche={recherche}
          pages={nombrePages}
          i={i}
        />
      )}
        </div>
        <aside className="nordic-sidebar">
          <ObjectifNoel
            aidees={famillesAidees}
            paniers={paniersNoel}
            langue={langue}
          />
          <section className="hero-cote">
            <h2>{i.points}</h2>
            <p className="hint">{i.lieuxNote}</p>
            <ListePoints
              points={POINTS_AUTORISES}
              langue={langue}
            />
          </section>
        </aside>
      </div>
    </main>
  );
}

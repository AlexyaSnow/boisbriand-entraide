import Link from "next/link";
import { notFound } from "next/navigation";
import { autoriser } from "@/src/lib/autorisation";
import { chatAutorise } from "@/src/domain/echange";
import { POINTS_AUTORISES } from "@/src/domain/points";
import { prisma } from "@/src/lib/prisma";
import { FormulaireMessage } from "@/src/ui/FormulaireMessage";
import { FormulaireLieu } from "@/src/ui/FormulaireLieu";
import { BoutonsCloture } from "@/src/ui/BoutonsCloture";

function versDatetimeLocal(d: Date | null): string {
  if (!d) return "";
  const p = new Intl.DateTimeFormat("en-CA", {
    timeZone: "America/Toronto",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hourCycle: "h23",
  }).formatToParts(d);
  const g = (t: string) => p.find((x) => x.type === t)?.value ?? "";
  return `${g("year")}-${g("month")}-${g("day")}T${g("hour")}:${g("minute")}`;
}

export default async function PageEchange({
  params,
}: {
  params: Promise<{ jeton: string }>;
}) {
  const { jeton } = await params;
  const acteur = await autoriser("participer");
  const echange = await prisma.echange.findUnique({
    where: { jeton },
    include: {
      annonce: true,
      messages: { include: { auteur: true }, orderBy: { createdAt: "asc" } },
    },
  });
  if (!echange) notFound();

  const moi = acteur?.id;
  const membre = moi === echange.offrantId || moi === echange.demandeurId;
  if (!membre) {
    return (
      <main>
        <h1>Jeton privé</h1>
        <p className="lede">Seuls les deux comptes de cet échange peuvent l’ouvrir.</p>
        <Link href="/">Retour</Link>
      </main>
    );
  }

  const ouvert = chatAutorise({
    jeton: echange.jeton,
    annonceId: echange.annonceId,
    offrantId: echange.offrantId,
    demandeurId: echange.demandeurId,
    statut: echange.statut,
  });

  const lieu = POINTS_AUTORISES.find((p) => p.id === echange.pointId);
  const quand = echange.creneauDebut
    ? echange.creneauDebut.toLocaleString("fr-CA", {
        timeZone: "America/Toronto",
      })
    : null;

  return (
    <main>
      <p className="hint">
        <Link href={`/annonce/${echange.annonceId}`}>{echange.annonce.titre}</Link>
        {" · "}
        <Link href="/mes-echanges">Messages</Link>
      </p>
      <h1>Jeton</h1>
      <p className="lede">Un item, un échange, un jeton. Pas de salon.</p>
      {lieu ? (
        <p className="ok">
          Lieu : {lieu.nom} — {lieu.adresseAffichee}
          {quand ? ` · ${quand}` : ""}
        </p>
      ) : (
        <p className="hint">Aucun lieu ni créneau pour l’instant.</p>
      )}
      {ouvert ? (
        <FormulaireLieu
          jeton={jeton}
          actuel={echange.pointId}
          creneau={versDatetimeLocal(echange.creneauDebut)}
        />
      ) : null}

      <ul className="liste">
        {echange.messages.length === 0 ? (
          <li className="point">
            <span className="meta">Aucun message pour l’instant.</span>
          </li>
        ) : (
          echange.messages.map((m) => (
            <li className="point" key={m.id}>
              <span className="nom">{m.auteur.name || m.auteur.email}</span>
              <span className="meta">{m.texte}</span>
            </li>
          ))
        )}
      </ul>

      {ouvert ? (
        <>
          <FormulaireMessage jeton={jeton} />
          <BoutonsCloture jeton={jeton} />
        </>
      ) : (
        <p className="ok">
          Échange {echange.statut === "remis" ? "remis" : "annulé"}. Plus de messages.
        </p>
      )}
    </main>
  );
}

import { revalidatePath } from "next/cache";
import {
  lireSupervision,
  modifierNotifications
} from "../../src/lib/supervision";

import styles from "./admin.module.css";

async function enregistrer(form: FormData) {
  "use server";

  await modifierNotifications(
    form.get("email") === "on"
  );

  revalidatePath("/admin");
}

export default async function Supervision({
  page = 1,
  severity = "TOUS"
}: {
  page?: number;
  severity?: string;
}) {
  const journal = await lireSupervision(page, severity);

  const pages = Math.max(
    1,
    Math.ceil(journal.total / 20)
  );

  return (
    <section className={styles.carte}>
      <h2>Supervision opérationnelle</h2>

      <p>
        Journal interne réservé au SUPER_ADMIN.
      </p>

      <form action={enregistrer}>
        <label>
          <input
            type="checkbox"
            name="email"
            defaultChecked={journal.emailEnabled}
          />
          {" "}Activer les courriels critiques
        </label>

        <p>
          Les avertissements et les résumés quotidiens
          restent dans le journal interne.
        </p>

        <button type="submit">
          Enregistrer les préférences
        </button>
      </form>

      <p role="status">
        Courriels critiques : {
          journal.emailEnabled
            ? "ACTIVÉS"
            : "DÉSACTIVÉS"
        }
      </p>

      <p>
        Lorsque le site est inaccessible, ce journal
        ne constitue pas un canal externe d’alerte.
      </p>

      <form method="get" action="/admin">
        <input
          type="hidden"
          name="section"
          value="supervision"
        />

        <label>
          Gravité{" "}
          <select
            name="q"
            defaultValue={severity}
          >
            <option value="TOUS">Tous</option>
            <option value="CRITIQUE">Critique</option>
            <option value="AVERTISSEMENT">
              Avertissement
            </option>
            <option value="OK">Normal</option>
          </select>
        </label>

        <button type="submit">Filtrer</button>
      </form>

      <h3>Journal — {journal.total} événements agrégés</h3>

      {journal.events.length === 0 && (
        <p>Aucun événement enregistré.</p>
      )}

      <ul className={styles.liste}>
        {journal.events.map((event, index) => (
          <li key={index}>
            <strong>
              {event.severity} — {event.title}
            </strong>

            <p>
              Occurrences : {event.occurrences}
            </p>

            <p>
              Première observation : {event.first_seen}
            </p>

            <p>
              Dernière observation : {event.last_seen}
            </p>
          </li>
        ))}
      </ul>

      <nav aria-label="Pagination de supervision">
        {page > 1 && (
          <a href={
            `/admin?section=supervision&page=${page - 1}` +
            `&q=${encodeURIComponent(severity)}`
          }>
            Précédent
          </a>
        )}

        {" "}Page {page} / {pages}{" "}

        {page < pages && (
          <a href={
            `/admin?section=supervision&page=${page + 1}` +
            `&q=${encodeURIComponent(severity)}`
          }>
            Suivant
          </a>
        )}
      </nav>
    </section>
  );
}

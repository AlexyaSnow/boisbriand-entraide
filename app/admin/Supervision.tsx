import { revalidatePath } from "next/cache";
import {
  lireSupervision,
  modifierNotifications,
} from "../../src/lib/supervision";
import styles from "./admin.module.css";

async function enregistrer(form: FormData) {
  "use server";

  await modifierNotifications(
    form.get("email") === "on",
  );

  revalidatePath("/admin");
}

export default async function Supervision({
  page,
  severity,
}: {
  page: number;
  severity: string;
}) {
  const journal = await lireSupervision(page, severity);

  const labels: Record<string, string> = {
    OK: "Normal",
    WARNING: "Avertissement",
    CRITICAL: "Critique",
  };

  const pages = Math.max(
    1, Math.ceil(journal.total / 20),
  );

  return (
    <section className={styles.carte}>
      <h2>Supervision</h2>

      <form action={enregistrer}>
        <label>
          <input
            type="checkbox"
            name="email"
            defaultChecked={journal.emailEnabled}
          />
          {" "}Recevoir les alertes critiques par courriel
        </label>

        <button type="submit">
          Enregistrer
        </button>
      </form>

      <p>
        Le journal interne reste actif lorsque les
        courriels sont désactivés. Il ne remplace pas
        une surveillance externe indépendante.
      </p>

      <form method="get" action="/admin">
        <input
          type="hidden"
          name="section"
          value="supervision"
        />

        <label>
          Gravité{" "}
          <select name="q" defaultValue={severity}>
            <option value="TOUS">Toutes</option>
            <option value="OK">Normal</option>
            <option value="WARNING">
              Avertissement
            </option>
            <option value="CRITICAL">
              Critique
            </option>
          </select>
        </label>

        <button type="submit">Filtrer</button>
      </form>

      {journal.events.length === 0 && (
        <p>Aucun événement disponible.</p>
      )}

      <ul className={styles.liste}>
        {journal.events.map((event, index) => (
          <li key={`${event.first_seen}-${index}`}>
            <strong>
              {labels[event.severity]} — {event.title}
            </strong>
            <p>
              Dernière observation :{" "}
              {new Date(event.last_seen)
                .toISOString()}
            </p>
            <p>Occurrences : {event.occurrences}</p>
          </li>
        ))}
      </ul>

      <nav aria-label="Pagination supervision">
        {journal.page > 1 && (
          <a href={
            `/admin?section=supervision&q=${
              encodeURIComponent(severity)
            }&page=${journal.page - 1}`
          }>
            Précédent
          </a>
        )}

        {" "}Page {journal.page} / {pages}{" "}

        {journal.page < pages && (
          <a href={
            `/admin?section=supervision&q=${
              encodeURIComponent(severity)
            }&page=${journal.page + 1}`
          }>
            Suivant
          </a>
        )}
      </nav>
    </section>
  );
}

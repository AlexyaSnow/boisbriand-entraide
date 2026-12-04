import type { Recherche } from "../domain/recherche";
import type { t } from "../i18n/textes";

type Props = {
  recherche: Recherche;
  i: ReturnType<typeof t>;
};

export default function RechercheAnnonces({
  recherche, i,
}: Props) {
  return (
    <form
      className="recherche-annonces"
      action="/#annonces"
      method="get"
      role="search"
      aria-label={i.rechercheTitre}
    >
      <div className="recherche-principale">
        <div className="recherche-champ">
          <label htmlFor="recherche-q">
            {i.rechercheTitre}
          </label>
          <input
            id="recherche-q"
            name="q"
            type="search"
            maxLength={100}
            defaultValue={recherche.q}
            placeholder={i.recherchePlaceholder}
          />
        </div>

        <button className="btn btn-primary" type="submit">
          {i.rechercheBouton}
        </button>

        <a className="recherche-reset" href="/#annonces">
          {i.rechercheReset}
        </a>
      </div>

      <fieldset className="recherche-types">
        <legend>{i.rechercheType}</legend>

        {[
          ["", i.rechercheToutes],
          ["offre", i.rechercheOffres],
          ["besoin", i.rechercheBesoins],
        ].map(([value, label]) => (
          <label key={value}>
            <input
              type="radio"
              name="type"
              value={value}
              defaultChecked={
                (recherche.type ?? "") === value
              }
            />
            <span>{label}</span>
          </label>
        ))}
      </fieldset>

      <div className="recherche-filtres">
        <div className="recherche-champ">
          <label htmlFor="recherche-categorie">
            {i.categorie}
          </label>
          <select
            id="recherche-categorie"
            name="categorie"
            defaultValue={recherche.categorie ?? ""}
          >
            <option value="">
              {i.rechercheToutes}
            </option>
            <option value="vetement">{i.vetement}</option>
            <option value="denree">{i.denree}</option>
            <option value="enfant">{i.enfant}</option>
            <option value="panier">{i.panier}</option>
            <option value="autre">{i.autre}</option>
          </select>
        </div>

        <div className="recherche-champ">
          <label htmlFor="recherche-tri">
            {i.rechercheTri}
          </label>
          <select
            id="recherche-tri"
            name="tri"
            defaultValue={recherche.tri}
          >
            <option value="recent">
              {i.rechercheRecent}
            </option>
            <option value="ancien">
              {i.rechercheAncien}
            </option>
          </select>
        </div>
      </div>
    </form>
  );
}

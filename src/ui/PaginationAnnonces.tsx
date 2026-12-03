import Link from "next/link";
import {
  urlRecherche,
  type Recherche,
} from "../domain/recherche";
import type { t } from "../i18n/textes";

type Props = {
  recherche: Recherche;
  pages: number;
  i: ReturnType<typeof t>;
};

export default function PaginationAnnonces({
  recherche, pages, i,
}: Props) {
  if (pages <= 1) return null;

  return (
    <nav
      className="recherche-pagination"
      aria-label={i.recherchePage}
    >
      {recherche.page > 1 && (
        <Link href={urlRecherche(
          recherche, recherche.page - 1
        )}>
          {i.recherchePrecedent}
        </Link>
      )}

      <span>
        {i.recherchePage} {recherche.page}
        {" "}{i.rechercheSur}{" "}{pages}
      </span>

      {recherche.page < pages && (
        <Link href={urlRecherche(
          recherche, recherche.page + 1
        )}>
          {i.rechercheSuivant}
        </Link>
      )}
    </nav>
  );
}

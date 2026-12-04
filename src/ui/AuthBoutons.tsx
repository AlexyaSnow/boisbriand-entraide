import { auth } from "@/auth";
import Link from "next/link";
import { prisma } from "@/src/lib/prisma";
import { aPermission } from "@/src/domain/rbac";
import { connexionGoogle, deconnexion } from "@/src/actions/session";
import { t, type Langue } from "@/src/i18n/textes";

export async function AuthBoutons({ langue }: { langue: Langue }) {
  const session = await auth();
  const i = t(langue);

  if (session?.user) {
    const acteur = session.user.id
      ? await prisma.user.findUnique({
          where: { id: session.user.id },
          select: {
            id: true,
            role: true,
            statutCompte: true,
          },
        })
      : null;
    return (
      <>
      {aPermission(acteur, "statistiques") && (
        <Link href="/admin">Administration</Link>
      )}
      <form action={deconnexion}>
        <button className="langue" type="submit">
          {i.deconnexion}
        </button>
      </form>
      </>
    );
  }

  return (
    <form action={connexionGoogle}>
      <button className="langue on" type="submit">
        {i.connexion}
      </button>
    </form>
  );
}

import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { autoriser } from "@/src/lib/autorisation";
import styles from "./admin.module.css";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Administration",
  robots: {
    index: false,
    follow: false,
  },
};

export default async function AdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const acteur = await autoriser("statistiques");

  if (!acteur) notFound();

  return (
    <section className={styles.admin}>
      <header className={styles.entete}>
        <div>
          <p>Entraide Boisbriand</p>
          <h1>Administration</h1>
        </div>
        <span className={styles.role}>
          {acteur.role}
        </span>
      </header>

      {children}
    </section>
  );
}

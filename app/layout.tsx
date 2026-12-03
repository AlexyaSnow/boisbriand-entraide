import type { Metadata } from "next";
import localFont from "next/font/local";
import Link from "next/link";
import "./globals.css";
import { langueActuelle } from "@/src/i18n/langue";
import { t } from "@/src/i18n/textes";
import { BasculeLangue } from "@/src/ui/BasculeLangue";
import { AuthBoutons } from "@/src/ui/AuthBoutons";
import { Pied } from "@/src/ui/Pied";

const sans = localFont({
  src: "./fonts/DM-Sans.woff2",
  weight: "400 700",
  style: "normal",
  display: "swap",
  variable: "--font-sans",
});
const serif = localFont({
  src: "./fonts/Fraunces.woff2",
  weight: "600",
  style: "normal",
  display: "swap",
  variable: "--font-serif",
});

export const metadata: Metadata = {
  title: "Entraide Boisbriand",
  description:
    "Publier un don ou un besoin et se rejoindre dans un lieu public à Boisbriand.",
};

export default async function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const langue = await langueActuelle();
  const i = t(langue);
  return (
    <html lang={langue}>
      <body className={`${sans.variable} ${serif.variable}`}>
        <div className="shell">
          <header className="top">
            <Link className="marque" href="/">
              {i.marque}
            </Link>
            <nav className="nav">
              <Link href="/offre">{i.offrir}</Link>
              <Link href="/besoin">{i.besoin}</Link>
              <Link href="/mes-echanges">{i.messages}</Link>
              <Link href="/favoris">{i.lieux}</Link>
              <BasculeLangue actuelle={langue} />
              <AuthBoutons langue={langue} />
            </nav>
          </header>
          {children}
          <Pied langue={langue} />
        </div>
      </body>
    </html>
  );
}

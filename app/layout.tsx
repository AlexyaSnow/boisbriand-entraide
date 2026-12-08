import type { Metadata } from "next";
import localFont from "next/font/local";
import Link from "next/link";
import "./globals.css";
import "./nordic.css";
import { BasculeTheme } from "@/src/ui/BasculeTheme";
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
  metadataBase: new URL("https://entraideboisbriand.com"),
  applicationName: "Entraide Boisbriand",
  openGraph: {
    type: "website",
    siteName: "Entraide Boisbriand",
    locale: "fr_CA",
    title: "Entraide Boisbriand",
    description: "Une plateforme locale pour offrir, demander et partager.",
    images: [{
      url: "/icons/icon-512.png",
      width: 512,
      height: 512,
      alt: "Entraide Boisbriand",
    }],
  },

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
    <html lang={langue} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html:
          `try {
            const t = localStorage.getItem("entraide-theme");
            document.documentElement.dataset.theme =
              t === "dark" || t === "light" ? t :
              "light";
          } catch {}`
        }} />
      </head>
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
              <BasculeTheme langue={langue} />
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

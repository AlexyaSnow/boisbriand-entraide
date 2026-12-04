"use client";

import { useState } from "react";
import { masquerAnnonce } from "@/src/actions/moderation";

export function BoutonMasquer({ id }: { id: string }) {
  const [motif, setMotif] = useState("");
  const [erreur, setErreur] = useState("");
  const [attente, setAttente] = useState(false);

  async function envoyer() {
    if (attente || motif.trim().length < 5) return;

    if (!confirm("Masquer cette annonce ?")) return;

    setAttente(true);
    setErreur("");

    try {
      const resultat = await masquerAnnonce(id, motif);

      if (resultat.ok) {
        window.location.assign("/");
        return;
      }

      setErreur(resultat.message);
    } catch {
      setErreur("Operation indisponible.");
    } finally {
      setAttente(false);
    }
  }

  return (
    <div>
      <label htmlFor={`motif-${id}`}>
        Motif administratif
      </label>

      <textarea
        id={`motif-${id}`}
        value={motif}
        maxLength={500}
        onChange={(e) => setMotif(e.target.value)}
      />

      <button
        className="btn btn-ghost"
        type="button"
        disabled={attente || motif.trim().length < 5}
        onClick={envoyer}
      >
        {attente ? "Traitement..." : "Masquer l'annonce"}
      </button>

      {erreur && <p role="alert">{erreur}</p>}
    </div>
  );
}

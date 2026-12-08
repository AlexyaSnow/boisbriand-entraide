"use client";

import { useEffect, useState } from "react";

export function BasculeTheme({
  langue,
}: {
  langue: string;
}) {
  const [sombre, setSombre] = useState(false);

  useEffect(() => {
    const actif =
      document.documentElement.dataset.theme === "dark";
    setSombre(actif);
  }, []);

  function basculer() {
    const prochain = !sombre;

    document.documentElement.dataset.theme =
      prochain ? "dark" : "light";

    try {
      localStorage.setItem(
        "entraide-theme",
        prochain ? "dark" : "light"
      );
    } catch {}

    setSombre(prochain);
  }

  const label = langue === "fr"
    ? "Thème sombre"
    : "Dark theme";

  return (
    <button
      type="button"
      className="theme-toggle"
      onClick={basculer}
      aria-label={label}
      aria-pressed={sombre}
      title={label}
    >
      <span aria-hidden="true">
        {sombre ? "☀" : "☾"}
      </span>
    </button>
  );
}

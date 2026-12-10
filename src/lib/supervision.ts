import { execFile } from "node:child_process";
import { promisify } from "node:util";
import path from "node:path";
import { autoriser } from "./autorisation";

const execute = promisify(execFile);

type Event = {
  severity: string;
  title: string;
  first_seen: string;
  last_seen: string;
  occurrences: number;
};

type Journal = {
  emailEnabled: boolean;
  total: number;
  page: number;
  events: Event[];
};

async function commande(args: string[]) {
  const script = path.join(
    process.cwd(),
    "scripts",
    "supervision.py"
  );

  const { stdout } = await execute(
    "python3",
    [script, ...args],
    {
      timeout: 20000,
      maxBuffer: 1024 * 1024
    }
  );

  return stdout;
}

export async function lireSupervision(
  page: number,
  severity: string
): Promise<Journal> {
  const acteur = await autoriser("configuration");

  if (!acteur) {
    throw new Error("Acces refuse");
  }

  const filtre = [
    "TOUS", "OK", "AVERTISSEMENT", "CRITIQUE"
  ].includes(severity) ? severity : "TOUS";

  const numero = Number.isSafeInteger(page)
    ? Math.max(1, Math.min(10000, page))
    : 1;

  return JSON.parse(
    await commande(["list", String(numero), filtre])
  ) as Journal;
}

export async function modifierNotifications(
  enabled: boolean
) {
  const acteur = await autoriser("configuration");

  if (!acteur) {
    throw new Error("Acces refuse");
  }

  await commande([
    "configure",
    acteur.id,
    enabled ? "1" : "0"
  ]);
}

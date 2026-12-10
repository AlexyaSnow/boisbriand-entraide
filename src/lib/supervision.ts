import {
  constants,
  type Stats,
} from "node:fs";
import {
  open,
  lstat,
  mkdir,
  rename,
  unlink,
} from "node:fs/promises";
import { homedir } from "node:os";
import { join } from "node:path";
import { randomUUID } from "node:crypto";
import { autoriser } from "./autorisation";

const MAX_BYTES = 1024 * 1024;

const TITLES = new Set([
  "Endpoint PostgreSQL",
  "Service Entraide",
  "Tunnel Cloudflare",
  "Service Docker",
  "PostgreSQL",
  "Application Next.js",
  "Disponibilite publique",
  "Stockage disque",
  "Memoire vive",
  "Temperature CPU",
  "Integrite des sauvegardes",
  "Sauvegarde distante",
  "Sauvegarde USB",
  "Sauvegarde locale",
  "Incident non classe",
  "Echec du moniteur",
  "Controle nominal",
]);

const SEVERITIES = new Set([
  "OK", "WARNING", "CRITICAL",
]);

type Event = {
  severity: string;
  title: string;
  first_seen: string;
  last_seen: string;
  occurrences: number;
};

function directory() {
  return process.env.ENTRAIDE_STATE_DIR ||
    join(homedir(), ".local", "state", "entraide");
}

function protectedOwner(info: Stats) {
  return typeof process.getuid === "function" &&
    info.uid === process.getuid() &&
    (info.mode & 0o077) === 0;
}

async function protectedDirectory(create = false) {
  const path = directory();

  if (create) {
    await mkdir(path, {
      recursive: true,
      mode: 0o700,
    });
  }

  const info = await lstat(path);

  if (!info.isDirectory() || !protectedOwner(info)) {
    throw new Error("Stockage de supervision invalide");
  }

  return path;
}

async function readJson(name: string, fallback: unknown) {
  try {
    const path = await protectedDirectory();

    const file = await open(
      join(path, name),
      constants.O_RDONLY |
        constants.O_NOFOLLOW |
        constants.O_NONBLOCK,
    );

    try {
      const info = await file.stat();

      if (
        !info.isFile() ||
        !protectedOwner(info) ||
        info.size > MAX_BYTES
      ) {
        throw new Error("Journal invalide");
      }

      const buffer = Buffer.alloc(MAX_BYTES + 1);
      const result = await file.read(
        buffer, 0, buffer.length, 0,
      );

      if (result.bytesRead > MAX_BYTES) {
        throw new Error("Journal trop volumineux");
      }

      return JSON.parse(
        buffer.subarray(0, result.bytesRead)
          .toString("utf8"),
      ) as unknown;
    } finally {
      await file.close();
    }
  } catch (error) {
    if (
      (error as NodeJS.ErrnoException).code === "ENOENT"
    ) {
      return fallback;
    }

    throw error;
  }
}

function validEvent(value: unknown): value is Event {
  if (!value || typeof value !== "object") return false;

  const e = value as Event;

  return SEVERITIES.has(e.severity) &&
    TITLES.has(e.title) &&
    typeof e.first_seen === "string" &&
    typeof e.last_seen === "string" &&
    Number.isFinite(Date.parse(e.first_seen)) &&
    Number.isFinite(Date.parse(e.last_seen)) &&
    Number.isSafeInteger(e.occurrences) &&
    e.occurrences >= 1 &&
    e.occurrences <= 1000000;
}

async function requireAdmin() {
  const actor = await autoriser("configuration");

  if (!actor || actor.role !== "SUPER_ADMIN") {
    throw new Error("Acces refuse");
  }

  return actor;
}

export async function lireSupervision(
  page: number,
  severity: string,
) {
  await requireAdmin();

  const raw = await readJson(
    "supervision-journal.json", [],
  );

  const preference = await readJson(
    "supervision-preference.json",
    { emailEnabled: false },
  );

  const events = Array.isArray(raw)
    ? raw.slice(0, 200).filter(validEvent)
    : [];

  const filtered = events.filter(
    event => !SEVERITIES.has(severity) ||
      event.severity === severity,
  );

  const number = Number.isSafeInteger(page)
    ? Math.max(1, Math.min(10, page))
    : 1;

  return {
    emailEnabled:
      (preference as { emailEnabled?: unknown } | null)
        ?.emailEnabled === true,
    total: filtered.length,
    page: number,
    events: filtered.slice(
      (number - 1) * 20,
      number * 20,
    ),
  };
}

export async function modifierNotifications(
  enabled: boolean,
) {
  const actor = await requireAdmin();

  if (typeof enabled !== "boolean") {
    throw new Error("Preference invalide");
  }

  const path = await protectedDirectory(true);

  const target = join(
    path, "supervision-preference.json",
  );

  const temporary = join(
    path, `.preference-${randomUUID()}`,
  );

  try {
    const file = await open(
      temporary,
      constants.O_WRONLY |
        constants.O_CREAT |
        constants.O_EXCL |
        constants.O_NOFOLLOW,
      0o600,
    );

    try {
      await file.writeFile(JSON.stringify({
        emailEnabled: enabled,
        updatedAt: new Date().toISOString(),
        actorId: actor.id,
      }) + "\n");

      await file.sync();
    } finally {
      await file.close();
    }

    await rename(temporary, target);

    const dir = await open(
      path, constants.O_RDONLY | constants.O_DIRECTORY,
    );

    try {
      await dir.sync();
    } finally {
      await dir.close();
    }
  } finally {
    await unlink(temporary).catch(error => {
      if (error.code !== "ENOENT") throw error;
    });
  }
}

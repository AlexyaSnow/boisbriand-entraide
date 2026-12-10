import {
  afterEach,
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";

import {
  mkdtemp,
  readFile,
  rm,
  writeFile,
} from "node:fs/promises";

import { tmpdir } from "node:os";
import { join } from "node:path";

vi.mock("../src/lib/autorisation", () => ({
  autoriser: vi.fn(),
}));

import { autoriser } from "../src/lib/autorisation";

import {
  lireSupervision,
  modifierNotifications,
} from "../src/lib/supervision";

let directory: string;

beforeEach(async () => {
  directory = await mkdtemp(
    join(tmpdir(), "haare-supervision-"),
  );

  vi.stubEnv("ENTRAIDE_STATE_DIR", directory);
  vi.resetAllMocks();
});

afterEach(async () => {
  vi.unstubAllEnvs();
  await rm(directory, {
    recursive: true,
    force: true,
  });
});

function actor(role: string) {
  vi.mocked(autoriser).mockResolvedValue({
    id: "test-actor",
    role,
    statutCompte: "ACTIF",
  } as NonNullable<
    Awaited<ReturnType<typeof autoriser>>
  >);
}

describe("Supervision administrative", () => {
  it("refuse une session non autorisee", async () => {
    vi.mocked(autoriser).mockResolvedValue(null);

    await expect(
      lireSupervision(1, "TOUS"),
    ).rejects.toThrow("Acces refuse");

    await expect(
      modifierNotifications(true),
    ).rejects.toThrow("Acces refuse");
  });

  for (const role of [
    "MEMBRE",
    "INTERVENANT",
    "ADMIN",
  ]) {
    it(`refuse le role ${role}`, async () => {
      actor(role);

      await expect(
        lireSupervision(1, "TOUS"),
      ).rejects.toThrow("Acces refuse");

      await expect(
        modifierNotifications(true),
      ).rejects.toThrow("Acces refuse");
    });
  }

  it("desactive les courriels par defaut", async () => {
    actor("SUPER_ADMIN");

    const result = await lireSupervision(1, "TOUS");

    expect(result.emailEnabled).toBe(false);
    expect(result.events).toEqual([]);
  });

  it("persiste la preference autorisee", async () => {
    actor("SUPER_ADMIN");

    await modifierNotifications(true);

    const data = JSON.parse(await readFile(
      join(directory, "supervision-preference.json"),
      "utf8",
    ));

    expect(data.emailEnabled).toBe(true);
    expect(data.actorId).toBe("test-actor");

    await modifierNotifications(false);

    expect(
      (await lireSupervision(1, "TOUS")).emailEnabled,
    ).toBe(false);
  });

  it("rejette les titres non autorises", async () => {
    actor("SUPER_ADMIN");

    await writeFile(
      join(directory, "supervision-journal.json"),
      JSON.stringify([{
        severity: "CRITICAL",
        title: "secret=DO_NOT_DISPLAY",
        first_seen: new Date().toISOString(),
        last_seen: new Date().toISOString(),
        occurrences: 1,
      }]),
      { mode: 0o600 },
    );

    expect(
      (await lireSupervision(1, "TOUS")).events,
    ).toEqual([]);
  });
});

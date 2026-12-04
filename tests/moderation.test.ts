import {
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";

const mocks = vi.hoisted(() => ({
  transaction: vi.fn(),
  acteur: vi.fn(),
  annonce: vi.fn(),
  update: vi.fn(),
  audit: vi.fn(),
}));

vi.mock("@/src/lib/prisma", () => ({
  prisma: {
    $transaction: mocks.transaction,
  },
}));

import { modererAnnonce } from "../src/lib/moderation";

const tx = {
  $queryRaw: vi.fn(async () => []),
  user: { findUnique: mocks.acteur },
  annonce: {
    findUnique: mocks.annonce,
    update: mocks.update,
  },
  auditAdministratif: {
    create: mocks.audit,
  },
};

beforeEach(() => {
  vi.resetAllMocks();

  mocks.transaction.mockImplementation(
    async (fn) => fn(tx),
  );

  mocks.acteur.mockResolvedValue({
    id: "acteur",
    role: "INTERVENANT",
    statutCompte: "ACTIF",
  });

  mocks.annonce.mockResolvedValue({
    id: "annonce",
    masquee: false,
    statut: "ouverte",
  });

  mocks.update.mockResolvedValue({});
  mocks.audit.mockResolvedValue({});
});

describe("Moderation transactionnelle", () => {
  for (const role of [
    "MEMBRE",
    "INTERVENANT",
    "ADMIN",
    "SUPER_ADMIN",
  ]) {
    it(`masquage par ${role}`, async () => {
      mocks.acteur.mockResolvedValue({
        id: "acteur",
        role,
        statutCompte: "ACTIF",
      });

      const resultat = await modererAnnonce(
        "acteur", "annonce", true, "Motif valide",
      );

      expect(resultat.ok).toBe(role !== "MEMBRE");

      if (role === "MEMBRE") {
        expect(mocks.update).not.toHaveBeenCalled();
        expect(mocks.audit).not.toHaveBeenCalled();
      }
    });
  }

  it("refuse un administrateur suspendu", async () => {
    mocks.acteur.mockResolvedValue({
      id: "acteur",
      role: "ADMIN",
      statutCompte: "SUSPENDU",
    });

    expect((await modererAnnonce(
      "acteur", "annonce", true, "Motif valide",
    )).ok).toBe(false);

    expect(mocks.update).not.toHaveBeenCalled();
  });

  it("refuse un acteur inexistant", async () => {
    mocks.acteur.mockResolvedValue(null);

    expect((await modererAnnonce(
      "acteur", "annonce", true, "Motif valide",
    )).ok).toBe(false);
  });

  it("refuse une annonce inexistante", async () => {
    mocks.annonce.mockResolvedValue(null);

    expect((await modererAnnonce(
      "acteur", "annonce", true, "Motif valide",
    )).ok).toBe(false);
  });

  it("refuse un motif trop court", async () => {
    expect((await modererAnnonce(
      "acteur", "annonce", true, "abc",
    )).ok).toBe(false);

    expect(mocks.transaction).not.toHaveBeenCalled();
  });

  it("refuse un motif trop long", async () => {
    expect((await modererAnnonce(
      "acteur", "annonce", true, "x".repeat(501),
    )).ok).toBe(false);
  });

  it("refuse une operation redondante", async () => {
    expect((await modererAnnonce(
      "acteur", "annonce", false, "Motif valide",
    )).ok).toBe(false);

    expect(mocks.update).not.toHaveBeenCalled();
  });

  it("conserve le statut metier", async () => {
    await modererAnnonce(
      "acteur", "annonce", true, "Motif valide",
    );

    expect(mocks.update).toHaveBeenCalledWith({
      where: { id: "annonce" },
      data: { masquee: true },
    });
  });

  it("journalise le masquage", async () => {
    await modererAnnonce(
      "acteur", "annonce", true, "Motif valide",
    );

    expect(mocks.audit).toHaveBeenCalledWith({
      data: {
        acteurId: "acteur",
        cibleId: "annonce",
        action: "ANNONCE_MASQUAGE",
        motif: "Motif valide",
        avant: {
          masquee: false,
          statut: "ouverte",
        },
        apres: {
          masquee: true,
          statut: "ouverte",
        },
      },
    });
  });

  it("restaure une annonce masquee", async () => {
    mocks.annonce.mockResolvedValue({
      id: "annonce",
      masquee: true,
      statut: "reservee",
    });

    expect((await modererAnnonce(
      "acteur", "annonce", false, "Motif valide",
    )).ok).toBe(true);

    expect(mocks.update).toHaveBeenCalledWith({
      where: { id: "annonce" },
      data: { masquee: false },
    });
  });

  it("utilise une transaction Serializable", async () => {
    await modererAnnonce(
      "acteur", "annonce", true, "Motif valide",
    );

    expect(mocks.transaction).toHaveBeenCalledWith(
      expect.any(Function),
      { isolationLevel: "Serializable" },
    );
  });

  it("propage un echec du journal", async () => {
    mocks.audit.mockRejectedValue(
      new Error("Audit indisponible"),
    );

    await expect(modererAnnonce(
      "acteur", "annonce", true, "Motif valide",
    )).rejects.toThrow("Audit indisponible");
  });
});

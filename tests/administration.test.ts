import {
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";

const m = vi.hoisted(() => ({
  transaction: vi.fn(),
  findUnique: vi.fn(),
  update: vi.fn(),
  deleteMany: vi.fn(),
  audit: vi.fn(),
}));

vi.mock("@/src/lib/prisma", () => ({
  prisma: { $transaction: m.transaction },
}));

import { administrerCompte } from "../src/lib/administration";

const admin = {
  id: "admin",
  role: "ADMIN",
  statutCompte: "ACTIF",
};

const membre = {
  id: "membre",
  role: "MEMBRE",
  statutCompte: "ACTIF",
};

const tx = {
  $queryRaw: vi.fn(async () => []),
  user: {
    findUnique: m.findUnique,
    update: m.update,
  },
  session: { deleteMany: m.deleteMany },
  auditAdministratif: { create: m.audit },
};

beforeEach(() => {
  vi.resetAllMocks();

  m.transaction.mockImplementation(async fn => fn(tx));

  m.findUnique
    .mockResolvedValueOnce(admin)
    .mockResolvedValueOnce(membre);

  m.update.mockResolvedValue({
    ...membre,
    statutCompte: "SUSPENDU",
  });

  m.deleteMany.mockResolvedValue({ count: 2 });
  m.audit.mockResolvedValue({});
});

describe("Administration des comptes", () => {
  it("suspend et revoque les sessions", async () => {
    const r = await administrerCompte(
      "admin", "membre",
      { action: "SUSPENSION" },
      "Motif valide",
    );

    expect(r.ok).toBe(true);

    expect(m.deleteMany).toHaveBeenCalledWith({
      where: { userId: "membre" },
    });

    expect(m.audit).toHaveBeenCalledTimes(1);
  });

  it("journalise avant et apres", async () => {
    await administrerCompte(
      "admin", "membre",
      { action: "SUSPENSION" },
      "Motif valide",
    );

    expect(m.audit).toHaveBeenCalledWith({
      data: {
        acteurId: "admin",
        cibleId: "membre",
        action: "SUSPENSION",
        motif: "Motif valide",
        avant: {
          role: "MEMBRE",
          statutCompte: "ACTIF",
        },
        apres: {
          role: "MEMBRE",
          statutCompte: "SUSPENDU",
        },
      },
    });
  });

  it("interdit la promotion en super admin", async () => {
    const r = await administrerCompte(
      "admin", "membre",
      { action: "ROLE", role: "SUPER_ADMIN" },
      "Motif valide",
    );

    expect(r.ok).toBe(false);
    expect(m.update).not.toHaveBeenCalled();
    expect(m.audit).not.toHaveBeenCalled();
  });

  it("interdit la modification de soi", async () => {
    const r = await administrerCompte(
      "admin", "admin",
      { action: "SUSPENSION" },
      "Motif valide",
    );

    expect(r.ok).toBe(false);
    expect(m.transaction).not.toHaveBeenCalled();
  });

  it("refuse un motif vide", async () => {
    const r = await administrerCompte(
      "admin", "membre",
      { action: "SUSPENSION" },
      "   ",
    );

    expect(r.ok).toBe(false);
    expect(m.transaction).not.toHaveBeenCalled();
  });

  it("refuse un motif non textuel", async () => {
    const r = await administrerCompte(
      "admin", "membre",
      { action: "SUSPENSION" },
      null as unknown as string,
    );

    expect(r.ok).toBe(false);
    expect(m.transaction).not.toHaveBeenCalled();
  });

  it("refuse une cible inexistante", async () => {
    m.findUnique.mockReset()
      .mockResolvedValueOnce(admin)
      .mockResolvedValueOnce(null);

    const r = await administrerCompte(
      "admin", "membre",
      { action: "SUSPENSION" },
      "Motif valide",
    );

    expect(r.ok).toBe(false);
    expect(m.update).not.toHaveBeenCalled();
  });

  it("refuse un acteur suspendu", async () => {
    m.findUnique.mockReset()
      .mockResolvedValueOnce({
        ...admin,
        statutCompte: "SUSPENDU",
      })
      .mockResolvedValueOnce(membre);

    const r = await administrerCompte(
      "admin", "membre",
      { action: "SUSPENSION" },
      "Motif valide",
    );

    expect(r.ok).toBe(false);
    expect(m.update).not.toHaveBeenCalled();
  });

  it("propage une erreur du journal", async () => {
    m.audit.mockRejectedValue(new Error("Audit indisponible"));

    await expect(administrerCompte(
      "admin", "membre",
      { action: "SUSPENSION" },
      "Motif valide",
    )).rejects.toThrow("Audit indisponible");
  });

  it("utilise Serializable", async () => {
    await administrerCompte(
      "admin", "membre",
      { action: "SUSPENSION" },
      "Motif valide",
    );

    expect(m.transaction).toHaveBeenCalledWith(
      expect.any(Function),
      { isolationLevel: "Serializable" },
    );
  });
});

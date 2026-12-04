import {
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";

const mocks = vi.hoisted(() => ({
  auth: vi.fn(),
  findUnique: vi.fn(),
}));

vi.mock("@/auth", () => ({
  auth: mocks.auth,
}));

vi.mock("@/src/lib/prisma", () => ({
  prisma: {
    user: {
      findUnique: mocks.findUnique,
    },
  },
}));

import {
  acteurActuel,
  autoriser,
} from "../src/lib/autorisation";

const membre = {
  id: "u1",
  role: "MEMBRE",
  statutCompte: "ACTIF",
};

const admin = {
  ...membre,
  role: "ADMIN",
};

beforeEach(() => {
  vi.resetAllMocks();

  mocks.auth.mockResolvedValue({
    user: { id: "u1" },
  });

  mocks.findUnique.mockResolvedValue(membre);
});

describe("Autorisation serveur", () => {
  it("refuse une session absente", async () => {
    mocks.auth.mockResolvedValue(null);

    expect(await autoriser("participer")).toBeNull();
    expect(mocks.findUnique).not.toHaveBeenCalled();
  });

  it("refuse une session sans identifiant", async () => {
    mocks.auth.mockResolvedValue({
      user: { email: "test@example.invalid" },
    });

    expect(await acteurActuel()).toBeNull();
  });

  it("refuse un utilisateur inexistant", async () => {
    mocks.findUnique.mockResolvedValue(null);

    expect(await autoriser("participer")).toBeNull();
  });

  it("autorise un membre actif", async () => {
    expect(await autoriser("participer")).toEqual(membre);
  });

  it("refuse la moderation a un membre", async () => {
    expect(await autoriser("moderer")).toBeNull();
  });

  it("autorise la moderation a un admin", async () => {
    mocks.findUnique.mockResolvedValue(admin);

    expect(await autoriser("moderer")).toEqual(admin);
  });

  it("refuse la nomination admin a un admin", async () => {
    mocks.findUnique.mockResolvedValue(admin);

    expect(await autoriser("nommerAdmin")).toBeNull();
  });

  it("refuse un compte suspendu", async () => {
    mocks.findUnique.mockResolvedValue({
      ...admin,
      statutCompte: "SUSPENDU",
    });

    expect(await autoriser("participer")).toBeNull();
    expect(await autoriser("moderer")).toBeNull();
  });

  it("ignore les privileges declares dans la session", async () => {
    mocks.auth.mockResolvedValue({
      user: {
        id: "u1",
        role: "SUPER_ADMIN",
        statutCompte: "ACTIF",
      },
    });

    expect(await autoriser("configuration")).toBeNull();
  });

  it("relit le role apres une retrogradation", async () => {
    mocks.findUnique
      .mockResolvedValueOnce(admin)
      .mockResolvedValueOnce(membre);

    expect(await autoriser("moderer")).toEqual(admin);
    expect(await autoriser("moderer")).toBeNull();
    expect(mocks.findUnique).toHaveBeenCalledTimes(2);
  });

  it("relit le statut apres une suspension", async () => {
    mocks.findUnique
      .mockResolvedValueOnce(membre)
      .mockResolvedValueOnce({
        ...membre,
        statutCompte: "SUSPENDU",
      });

    expect(await autoriser("participer")).toEqual(membre);
    expect(await autoriser("participer")).toBeNull();
  });

  it("ne selectionne aucune donnee personnelle inutile", async () => {
    await acteurActuel();

    expect(mocks.findUnique).toHaveBeenCalledWith({
      where: { id: "u1" },
      select: {
        id: true,
        role: true,
        statutCompte: true,
      },
    });
  });

  it("ne transforme pas une panne DB en autorisation", async () => {
    mocks.findUnique.mockRejectedValue(
      new Error("PostgreSQL indisponible"),
    );

    await expect(
      autoriser("participer"),
    ).rejects.toThrow("PostgreSQL indisponible");
  });
});

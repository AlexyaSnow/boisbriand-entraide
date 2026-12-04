import {
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";

const m = vi.hoisted(() => ({
  annonce: vi.fn(),
  reponse: vi.fn(),
  creer: vi.fn(),
  transaction: vi.fn(),
  update: vi.fn(),
}));

vi.mock("@/src/lib/autorisation", () => ({
  autoriser: vi.fn(async () => ({
    id: "membre",
    role: "MEMBRE",
    statutCompte: "ACTIF",
  })),
}));

vi.mock("@/src/lib/prisma", () => ({
  prisma: {
    annonce: {
      findUnique: m.annonce,
      update: m.update,
    },
    reponse: {
      findUnique: m.reponse,
      create: m.creer,
    },
    echange: { create: m.creer },
    $transaction: m.transaction,
  },
}));

vi.mock("next/cache", () => ({
  revalidatePath: vi.fn(),
}));

vi.mock("next/navigation", () => ({
  redirect: vi.fn(),
}));

import { repondreAnnonce } from "../src/actions/repondre";
import { accepterReponse } from "../src/actions/accepter";

beforeEach(() => {
  vi.clearAllMocks();
});

describe("Interactions avec annonces masquees", () => {
  it("refuse une nouvelle reponse", async () => {
    m.annonce.mockResolvedValue({
      id: "annonce",
      auteurId: "autre",
      statut: "ouverte",
      masquee: true,
    });

    expect(await repondreAnnonce("annonce"))
      .toMatchObject({ ok: false });

    expect(m.creer).not.toHaveBeenCalled();
  });

  it("refuse une nouvelle acceptation", async () => {
    m.reponse.mockResolvedValue({
      id: "reponse",
      auteurId: "autre",
      annonce: {
        id: "annonce",
        auteurId: "membre",
        statut: "ouverte",
        masquee: true,
        type: "offre",
      },
    });

    expect(await accepterReponse("reponse"))
      .toMatchObject({ ok: false });

    expect(m.transaction).not.toHaveBeenCalled();
    expect(m.creer).not.toHaveBeenCalled();
    expect(m.update).not.toHaveBeenCalled();
  });
});

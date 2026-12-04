import {
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";

const mocks = vi.hoisted(() => ({
  autoriser: vi.fn(),
  accesDB: vi.fn(),
  photo: vi.fn(),
}));

vi.mock("@/src/lib/autorisation", () => ({
  autoriser: mocks.autoriser,
}));

vi.mock("@/src/lib/prisma", () => ({
  prisma: new Proxy({}, {
    get() {
      mocks.accesDB();
      throw new Error("Acces DB interdit dans ce test");
    },
  }),
}));

vi.mock("@/src/lib/stockage-photo", () => ({
  enregistrerPhoto: mocks.photo,
}));

vi.mock("next/cache", () => ({
  revalidatePath: vi.fn(),
}));

vi.mock("next/navigation", () => ({
  redirect: vi.fn(),
}));

import { publierAnnonce } from "../src/actions/annonce";
import { accepterReponse } from "../src/actions/accepter";
import { cloturerJeton } from "../src/actions/cloturer";
import { repondreAnnonce } from "../src/actions/repondre";
import { posterMessage } from "../src/actions/message";
import { choisirLieuJeton } from "../src/actions/lieu";
import {
  ajouterFavori,
  retirerFavori,
} from "../src/actions/favoris";

const operations = [
  {
    nom: "publier",
    executer: () => publierAnnonce("offre", new FormData()),
  },
  {
    nom: "accepter",
    executer: () => accepterReponse("test"),
  },
  {
    nom: "cloturer",
    executer: () => cloturerJeton("test", "remis"),
  },
  {
    nom: "repondre",
    executer: () => repondreAnnonce("test"),
  },
  {
    nom: "message",
    executer: () => posterMessage("test", new FormData()),
  },
  {
    nom: "lieu",
    executer: () => choisirLieuJeton("test", new FormData()),
  },
  {
    nom: "ajouter favori",
    executer: () => ajouterFavori(new FormData()),
  },
  {
    nom: "retirer favori",
    executer: () => retirerFavori("test"),
  },
];

beforeEach(() => {
  vi.clearAllMocks();
  mocks.autoriser.mockResolvedValue(null);
});

describe("Actions protegees par RBAC", () => {
  for (const operation of operations) {
    it(`${operation.nom} refuse sans autorisation`, async () => {
      const resultat = await operation.executer();

      expect(resultat).toMatchObject({ ok: false });
      expect(mocks.autoriser)
        .toHaveBeenCalledWith("participer");

      expect(mocks.accesDB).not.toHaveBeenCalled();
      expect(mocks.photo).not.toHaveBeenCalled();
    });

    it(`${operation.nom} refuse si autorisation indisponible`, async () => {
      mocks.autoriser.mockRejectedValueOnce(
        new Error("Autorisation indisponible"),
      );

      await expect(operation.executer())
        .rejects.toThrow("Autorisation indisponible");

      expect(mocks.accesDB).not.toHaveBeenCalled();
      expect(mocks.photo).not.toHaveBeenCalled();
    });
  }
});

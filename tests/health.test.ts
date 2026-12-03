import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("../src/lib/prisma", () => ({
  prisma: {
    $queryRaw: vi.fn(),
  },
}));

import { prisma } from "../src/lib/prisma";
import { GET } from "../app/api/health/route";

describe("sante applicative", () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it("retourne HTTP 200 lorsque PostgreSQL fonctionne", async () => {
    vi.mocked(prisma.$queryRaw).mockResolvedValue([{ result: 1 }]);

    const response = await GET();

    expect(response.status).toBe(200);
    expect(await response.json()).toEqual({ status: "ok" });
    expect(prisma.$queryRaw).toHaveBeenCalledTimes(1);
  });

  it("retourne HTTP 503 lorsque PostgreSQL est indisponible", async () => {
    vi.mocked(prisma.$queryRaw).mockRejectedValue(
      new Error("Erreur interne PostgreSQL"),
    );

    const response = await GET();

    expect(response.status).toBe(503);
    expect(await response.json()).toEqual({
      status: "unavailable",
    });
  });

  it("interdit la mise en cache du diagnostic", async () => {
    vi.mocked(prisma.$queryRaw).mockResolvedValue([{ result: 1 }]);

    const response = await GET();

    expect(response.headers.get("Cache-Control")).toBe("no-store");
  });
});

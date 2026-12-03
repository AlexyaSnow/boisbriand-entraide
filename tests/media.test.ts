import { beforeEach, describe, expect, it, vi } from "vitest";
import { readFile } from "fs/promises";
import { GET } from "../app/media/annonces/[fichier]/route";

vi.mock("fs/promises", () => ({
  readFile: vi.fn(),
}));

function appeler(fichier: string, etag?: string) {
  return GET(
    new Request("http://localhost/media", {
      headers: etag ? { "If-None-Match": etag } : {},
    }),
    { params: Promise.resolve({ fichier }) },
  );
}

describe("Distribution des medias", () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(readFile).mockResolvedValue(
      Buffer.from("image-test")
    );
  });

  it("retourne une image WebP", async () => {
    const r = await appeler("photo.webp");
    expect(r.status).toBe(200);
    expect(r.headers.get("content-type")).toBe("image/webp");
    expect(r.headers.get("etag")).toBeTruthy();
  });

  it("respecte le type JPEG", async () => {
    const r = await appeler("photo.jpg");
    expect(r.headers.get("content-type")).toBe("image/jpeg");
  });

  it("respecte le type PNG", async () => {
    const r = await appeler("photo.png");
    expect(r.headers.get("content-type")).toBe("image/png");
  });

  it("revalide une image inchangee", async () => {
    const initial = await appeler("photo.webp");
    const r = await appeler(
      "photo.webp", initial.headers.get("etag")!
    );
    expect(r.status).toBe(304);
    expect(await r.text()).toBe("");
  });

  it("renvoie une image si son empreinte change", async () => {
    const r = await appeler("photo.webp", '"ancienne"');
    expect(r.status).toBe(200);
  });

  it("refuse un nom de fichier invalide", async () => {
    const r = await appeler("../secret.txt");
    expect(r.status).toBe(400);
    expect(readFile).not.toHaveBeenCalled();
  });

  it("retourne 404 pour une image absente", async () => {
    vi.mocked(readFile).mockRejectedValue(
      Object.assign(new Error(), { code: "ENOENT" })
    );
    expect((await appeler("photo.webp")).status).toBe(404);
  });

  it("distingue une erreur de stockage", async () => {
    vi.mocked(readFile).mockRejectedValue(
      Object.assign(new Error(), { code: "EACCES" })
    );
    expect((await appeler("photo.webp")).status).toBe(500);
  });
});

import { readFile } from "fs/promises";
import { createHash } from "node:crypto";
import path from "path";
import { NextResponse } from "next/server";
import { prisma } from "@/src/lib/prisma";
import { autoriser } from "@/src/lib/autorisation";

export const dynamic = "force-dynamic";

const TYPES: Record<string, string> = {
  webp: "image/webp",
  jpg: "image/jpeg",
  jpeg: "image/jpeg",
  png: "image/png",
};

export async function GET(
  req: Request,
  { params }: { params: Promise<{ fichier: string }> },
) {
  const { fichier } = await params;

  if (!/^[a-z0-9-]+\.(webp|jpg|jpeg|png)$/i.test(fichier)) {
    return new NextResponse("non", { status: 400 });
  }

  const cible = path.join(
    process.cwd(), "uploads", "annonces", fichier
  );

  try {
    const original = fichier.replace(/-sm\.webp$/i, ".webp");
    const miniature = original.replace(/\.webp$/i, "-sm.webp");

    const urls = [...new Set(
      [fichier, original, miniature].map(
        nom => `/media/annonces/${nom}`,
      ),
    )];

    const correspondance = {
      OR: [
        { photoUrl: { in: urls } },
        { photos: { hasSome: urls } },
      ],
    };

    const visible = await prisma.annonce.findFirst({
      where: {
        masquee: false,
        ...correspondance,
      },
      select: { id: true },
    });

    if (!visible) {
      const acteur = await autoriser("participer");

      const privee = acteur
        ? await prisma.annonce.findFirst({
            where: {
              AND: [
                correspondance,
                {
                  echange: {
                    is: {
                      OR: [
                        { offrantId: acteur.id },
                        { demandeurId: acteur.id },
                      ],
                    },
                  },
                },
              ],
            },
            select: { id: true },
          })
        : null;

      if (!privee) {
        return new NextResponse("absente", {
          status: 404,
          headers: { "Cache-Control": "no-store" },
        });
      }
    }

    const data = await readFile(cible);
    const extension = path.extname(fichier).slice(1).toLowerCase();

    const etag = '"' +
      createHash("sha256").update(data).digest("hex") + '"';

    const headers = {
      "Content-Type": TYPES[extension],
      "Cache-Control": "private, no-cache, must-revalidate",
      "ETag": etag,
      "X-Content-Type-Options": "nosniff",
    };

    const condition = req.headers.get("if-none-match");

    if (
      condition === "*" ||
      condition?.split(",").some(
        value => value.trim().replace(/^W\//, "") === etag
      )
    ) {
      return new NextResponse(null, {
        status: 304,
        headers,
      });
    }

    return new NextResponse(data, { headers });

  } catch (error) {
    const code = (error as NodeJS.ErrnoException).code;

    return new NextResponse(
      code === "ENOENT" ? "absente" : "indisponible",
      {
        status: code === "ENOENT" ? 404 : 500,
        headers: { "Cache-Control": "no-store" },
      },
    );
  }
}

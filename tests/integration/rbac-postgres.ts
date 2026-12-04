import assert from "node:assert/strict";
import { prisma } from "@/src/lib/prisma";
import { administrerCompte } from "@/src/lib/administration";
import { modererAnnonce } from "@/src/lib/moderation";

async function principal() {
  const url = new URL(process.env.DATABASE_URL || "");

  assert.equal(process.env.RBAC_INTEGRATION_ISOLEE, "1");
  assert.equal(url.hostname, "127.0.0.1");
  assert.ok(Number(url.port) > 1024);
  assert.notEqual(url.port, "5432");
  assert.equal(url.pathname, "/rbac_integration");
  assert.equal(await prisma.user.count(), 0);
  assert.equal(await prisma.auditAdministratif.count(), 0);

  const fondateur = await prisma.user.create({
    data: {
      email: "fondateur@example.test",
      role: "SUPER_ADMIN",
    },
  });

  const membre = await prisma.user.create({
    data: { email: "membre@example.test" },
  });

  const intervenant = await prisma.user.create({
    data: {
      email: "intervenant@example.test",
      role: "INTERVENANT",
    },
  });

  const annonce = await prisma.annonce.create({
    data: {
      type: "offre",
      titre: "Annonce synthetique",
      categorie: "autre",
      auteurId: membre.id,
    },
  });

  await prisma.session.create({
    data: {
      sessionToken: "session-synthetique",
      userId: membre.id,
      expires: new Date(Date.now() + 3600000),
    },
  });

  const refus = await administrerCompte(
    membre.id,
    fondateur.id,
    { action: "SUSPENSION" },
    "Tentative non autorisee",
  );

  assert.equal(refus.ok, false);
  assert.equal(await prisma.auditAdministratif.count(), 0);
  console.log("OK : refus non autorise");

  const suspension = await administrerCompte(
    fondateur.id,
    membre.id,
    { action: "SUSPENSION" },
    "Suspension synthetique",
  );

  assert.equal(suspension.ok, true);

  assert.equal(
    await prisma.session.count({
      where: { userId: membre.id },
    }),
    0,
  );

  assert.equal(
    (await prisma.user.findUniqueOrThrow({
      where: { id: membre.id },
    })).statutCompte,
    "SUSPENDU",
  );

  console.log("OK : suspension et revocation");

  const masque = await modererAnnonce(
    intervenant.id,
    annonce.id,
    true,
    "Masquage synthetique",
  );

  assert.equal(masque.ok, true);

  const masquee = await prisma.annonce.findUniqueOrThrow({
    where: { id: annonce.id },
  });

  assert.equal(masquee.masquee, true);
  assert.equal(masquee.statut, "ouverte");

  console.log("OK : masquage reversible");

  const restauration = await modererAnnonce(
    intervenant.id,
    annonce.id,
    false,
    "Restauration synthetique",
  );

  assert.equal(restauration.ok, true);

  const reactive = await administrerCompte(
    fondateur.id,
    membre.id,
    { action: "REACTIVATION" },
    "Reactivation synthetique",
  );

  assert.equal(reactive.ok, true);

  assert.equal(
    (await prisma.user.findUniqueOrThrow({
      where: { id: membre.id },
    })).statutCompte,
    "ACTIF",
  );

  assert.equal(
    (await prisma.annonce.findUniqueOrThrow({
      where: { id: annonce.id },
    })).masquee,
    false,
  );

  assert.equal(await prisma.auditAdministratif.count(), 4);

  console.log("OK : restauration et audit");

  const concurrence = await Promise.all([
    modererAnnonce(
      intervenant.id,
      annonce.id,
      true,
      "Masquage concurrent A",
    ),
    modererAnnonce(
      intervenant.id,
      annonce.id,
      true,
      "Masquage concurrent B",
    ),
  ]);

  assert.equal(concurrence.filter(r => r.ok).length, 1);
  assert.equal(await prisma.auditAdministratif.count(), 5);

  console.log("OK : concurrence et audit unique");
  console.log("INTEGRATION_RBAC_OK");
}

principal()
  .catch(erreur => {
    console.error(erreur);
    process.exitCode = 1;
  })
  .finally(() => prisma.$disconnect());

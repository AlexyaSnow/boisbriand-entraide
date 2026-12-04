const assert = require("node:assert/strict");
const { PrismaClient } = require("@prisma/client");
const prisma = new PrismaClient();

async function principal() {
    const id = process.env.FONDATEUR_ID;
    const nom = process.env.FONDATEUR_NOM;

    assert.ok(process.env.DATABASE_URL);
    assert.ok(id && nom);
    assert.equal(process.env.CONFIRMER_FONDATEUR, id);

    const resultat = await prisma.$transaction(async tx => {
        await tx.$executeRaw`
            SELECT pg_advisory_xact_lock(141076)
        `;

        await tx.$queryRaw`
            SELECT "id" FROM "User"
            WHERE "id" = ${id}
            FOR UPDATE
        `;

        const cible = await tx.user.findUniqueOrThrow({
            where: { id }
        });

        assert.equal(cible.name, nom);
        assert.equal(cible.statutCompte, "ACTIF");

        const fondateurs = await tx.user.findMany({
            where: { role: "SUPER_ADMIN" }
        });

        if (
            fondateurs.length === 1 &&
            fondateurs[0].id === id
        ) return "DEJA_INITIALISE";

        assert.equal(fondateurs.length, 0);

        await tx.user.update({
            where: { id },
            data: { role: "SUPER_ADMIN" }
        });

        await tx.session.deleteMany({
            where: { userId: id }
        });

        await tx.auditAdministratif.create({
            data: {
                acteurId: id,
                cibleId: id,
                action: "INITIALISATION_FONDATEUR",
                motif: "Initialisation hors application autorisee",
                avant: {
                    role: cible.role,
                    statutCompte: cible.statutCompte
                },
                apres: {
                    role: "SUPER_ADMIN",
                    statutCompte: "ACTIF"
                }
            }
        });

        return "INITIALISE";
    }, {
        isolationLevel: "Serializable"
    });

    console.log("FONDATEUR=" + resultat);
}

principal()
    .catch(e => {
        console.error(e.message);
        process.exitCode = 1;
    })
    .finally(() => prisma.$disconnect());

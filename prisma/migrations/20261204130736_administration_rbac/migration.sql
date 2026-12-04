-- CreateEnum
CREATE TYPE "RoleUtilisateur" AS ENUM ('MEMBRE', 'INTERVENANT', 'ADMIN', 'SUPER_ADMIN');

-- CreateEnum
CREATE TYPE "StatutCompte" AS ENUM ('ACTIF', 'SUSPENDU');

-- AlterTable
ALTER TABLE "User" ADD COLUMN     "role" "RoleUtilisateur" NOT NULL DEFAULT 'MEMBRE',
ADD COLUMN     "statutCompte" "StatutCompte" NOT NULL DEFAULT 'ACTIF';

-- CreateTable
CREATE TABLE "AuditAdministratif" (
    "id" TEXT NOT NULL,
    "acteurId" TEXT NOT NULL,
    "cibleId" TEXT NOT NULL,
    "action" TEXT NOT NULL,
    "motif" TEXT NOT NULL,
    "avant" JSONB,
    "apres" JSONB,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "AuditAdministratif_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE INDEX "AuditAdministratif_acteurId_createdAt_idx" ON "AuditAdministratif"("acteurId", "createdAt");

-- CreateIndex
CREATE INDEX "AuditAdministratif_cibleId_createdAt_idx" ON "AuditAdministratif"("cibleId", "createdAt");

-- CreateIndex
CREATE INDEX "AuditAdministratif_createdAt_idx" ON "AuditAdministratif"("createdAt");

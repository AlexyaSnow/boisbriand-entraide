import tempfile
import unittest

from pathlib import Path

from scripts.deploiement.demarrage import restaurer_pointeur
from scripts.deploiement.journal import ecrire, lire
from scripts.deploiement.livraison import basculer


class DemarrageTests(unittest.TestCase):

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        self.root = Path(tmp.name)
        self.releases = self.root / "releases"
        self.releases.mkdir()

        self.old = self.version("ancienne")
        self.new = self.version("candidate")

        self.link = self.root / "active"
        self.link.symlink_to(self.old)

        self.journal = self.root / "transaction.json"

    def version(self, nom):
        p = self.releases / nom
        p.mkdir()

        for d in (
            ".next", "node_modules",
            "prisma/migrations"
        ):
            (p / d).mkdir(parents=True)

        for fichier in (
            "package.json",
            "package-lock.json",
            ".next/BUILD_ID",
            "prisma/schema.prisma",
            "prisma/migrations/init.sql"
        ):
            (p / fichier).write_text("temoin")

        return p

    def etat(self, etat):
        ecrire(self.journal, {
            "ancienne": str(self.old),
            "candidate": str(self.new),
            "etat": etat
        })

    def test_absence_transaction(self):
        self.assertEqual(
            restaurer_pointeur(self.root),
            "AUCUNE_TRANSACTION"
        )

    def test_interruption_bascule(self):
        self.etat("BASCULE")
        basculer(self.link, self.new)

        self.assertEqual(
            restaurer_pointeur(self.root),
            "POINTEUR_RESTAURE"
        )

        self.assertEqual(self.link.resolve(), self.old)

    def test_interruption_validation(self):
        self.etat("VALIDATION")
        basculer(self.link, self.new)

        restaurer_pointeur(self.root)

        self.assertEqual(self.link.resolve(), self.old)

    def test_confirmation_conservee(self):
        self.etat("CONFIRME")
        basculer(self.link, self.new)

        self.assertEqual(
            restaurer_pointeur(self.root),
            "CONFIRME"
        )

        self.assertEqual(self.link.resolve(), self.new)

    def test_confirmation_incoherente(self):
        self.etat("CONFIRME")

        with self.assertRaises(ValueError):
            restaurer_pointeur(self.root)

    def test_rollback_non_confirme(self):
        self.etat("VALIDATION")
        basculer(self.link, self.new)

        restaurer_pointeur(self.root)

        self.assertEqual(
            lire(self.journal)["etat"],
            "VALIDATION"
        )

    def test_sql_incompatible(self):
        self.etat("BASCULE")
        basculer(self.link, self.new)

        (self.new / "prisma/schema.prisma").write_text(
            "incompatible"
        )

        with self.assertRaises(ValueError):
            restaurer_pointeur(self.root)

    def test_reprise_idempotente(self):
        self.etat("BASCULE")
        basculer(self.link, self.new)

        restaurer_pointeur(self.root)
        restaurer_pointeur(self.root)

        self.assertEqual(self.link.resolve(), self.old)

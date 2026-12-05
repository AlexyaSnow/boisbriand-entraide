import tempfile
import unittest

from pathlib import Path

from scripts.deploiement.agent import (
    executer, isoler, quarantaine
)
from scripts.deploiement.integrite import construire
from scripts.deploiement.controleur import sous_verrou


class AgentTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.root = Path(self.tmp.name)
        self.releases = self.root / "releases"
        self.releases.mkdir()

        self.a = "a" * 40
        self.b = "b" * 40

        self.old = self.version(self.a)
        self.new = self.version(self.b)

        self.link = self.root / "active"
        self.link.symlink_to(self.old)

        self.manifest = construire(self.new, self.b)
        self.process = self.old

        self.preparations = 0
        self.backups = 0
        self.restarts = 0

        self.backup_ok = True
        self.reject_new = False
        self.active_ok = True

    def version(self, sha):
        p = self.releases / sha
        p.mkdir()

        for dossier in (
            ".next", "node_modules",
            "prisma/migrations"
        ):
            (p / dossier).mkdir(parents=True)

        for nom, contenu in {
            ".revision": sha,
            "package.json": "{}",
            "package-lock.json": "{}",
            ".next/BUILD_ID": sha,
            "prisma/schema.prisma": "schema",
            "prisma/migrations/init.sql": "migration"
        }.items():
            (p / nom).write_text(contenu)

        return p

    def prepare(self, sha):
        self.preparations += 1
        self.assertEqual(sha, self.b)
        return self.new, self.manifest

    def backup(self):
        self.backups += 1
        return self.backup_ok

    def restart(self):
        self.restarts += 1
        self.process = self.link.resolve()

    def health(self):
        if not self.active_ok:
            return False

        if self.reject_new and self.process == self.new:
            return False

        return self.process == self.link.resolve()

    def authorize(self, active):
        if active == self.b:
            return self.b, "DEJA_DEPLOYE"
        return self.b, "AUTORISE"

    def run_agent(self, authorize=None):
        return executer(
            self.root,
            self.prepare,
            self.backup,
            self.restart,
            self.health,
            authorize or self.authorize
        )

    def test_success(self):
        self.assertEqual(self.run_agent(), "DEPLOYE")
        self.assertEqual(self.link.resolve(), self.new)

    def test_idempotence(self):
        self.assertEqual(self.run_agent(), "DEPLOYE")
        self.assertEqual(self.run_agent(), "DEJA_DEPLOYE")
        self.assertEqual(self.preparations, 1)

    def test_ci_pending(self):
        result = self.run_agent(
            lambda active: (self.b, "ATTENTE_CI")
        )
        self.assertEqual(result, "ATTENTE_CI")
        self.assertEqual(self.preparations, 0)

    def test_ci_failure(self):
        result = self.run_agent(
            lambda active: (self.b, "REFUS_CI")
        )
        self.assertEqual(result, "REFUS_CI")
        self.assertEqual(self.restarts, 0)

    def test_quarantine(self):
        isoler(
            self.root / "quarantaine.json",
            self.b, "ECHEC"
        )
        self.assertEqual(
            self.run_agent(), "REFUS_QUARANTAINE"
        )
        self.assertEqual(self.preparations, 0)

    def test_integrity(self):
        (self.new / ".next/BUILD_ID").write_text("altered")
        self.assertEqual(
            self.run_agent(), "REFUS_INTEGRITE"
        )
        self.assertEqual(self.backups, 0)

    def test_sql(self):
        (self.new / "prisma/schema.prisma").write_text("new")
        self.manifest = construire(self.new, self.b)

        self.assertEqual(self.run_agent(), "REFUS_SQL")
        self.assertEqual(self.backups, 0)

    def test_backup(self):
        self.backup_ok = False

        self.assertEqual(
            self.run_agent(), "REFUS_SAUVEGARDE"
        )
        self.assertEqual(self.link.resolve(), self.old)

    def test_rollback_quarantine(self):
        self.reject_new = True

        self.assertEqual(self.run_agent(), "ROLLBACK_OK")
        self.assertEqual(self.link.resolve(), self.old)

        self.assertIn(
            self.b,
            quarantaine(self.root / "quarantaine.json")
        )

        self.assertEqual(
            self.run_agent(), "REFUS_QUARANTAINE"
        )

    def test_global_lock(self):
        result = sous_verrou(
            self.root / "agent.lock",
            self.run_agent
        )

        self.assertEqual(result, "OCCUPE")
        self.assertEqual(self.preparations, 0)

    def test_revision_changed(self):
        decisions = iter([
            (self.b, "AUTORISE"),
            ("c" * 40, "AUTORISE")
        ])

        self.assertEqual(
            self.run_agent(lambda active: next(decisions)),
            "REFUS_SAUVEGARDE"
        )
        self.assertEqual(self.restarts, 0)

    def test_unhealthy_active(self):
        self.active_ok = False

        self.assertEqual(
            self.run_agent(), "REFUS_SANTE_ACTIVE"
        )
        self.assertEqual(self.preparations, 0)

    def test_integrity_after_backup(self):
        def backup():
            (self.new / ".next/BUILD_ID").write_text("bad")
            return True

        self.backup = backup

        self.assertEqual(
            self.run_agent(), "REFUS_SAUVEGARDE"
        )
        self.assertEqual(self.restarts, 0)

    def test_quarantine_persistence(self):
        p = self.root / "quarantaine.json"

        isoler(p, self.a, "A")
        isoler(p, self.b, "B")

        self.assertEqual(
            quarantaine(p),
            {self.a: "A", self.b: "B"}
        )


if __name__ == "__main__":
    unittest.main()

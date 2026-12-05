import hashlib
import tempfile
import unittest

from pathlib import Path

from scripts.deploiement.integrite import (
    inventaire_moteurs
)


class IntegriteMoteursTests(unittest.TestCase):

    def test_moteur_inventorie(self):
        with tempfile.TemporaryDirectory() as tmp:
            racine = Path(tmp)
            p = (
                racine /
                "node_modules/.prisma/client" /
                "libquery_engine-test.so.node"
            )

            p.parent.mkdir(parents=True)
            p.write_bytes(b"moteur")

            resultat = inventaire_moteurs(racine)

            self.assertEqual(
                resultat[str(p.relative_to(racine))],
                hashlib.sha256(b"moteur").hexdigest()
            )

    def test_alteration_detectable(self):
        with tempfile.TemporaryDirectory() as tmp:
            racine = Path(tmp)
            p = (
                racine /
                "node_modules/@prisma/engines" /
                "schema-engine-test"
            )

            p.parent.mkdir(parents=True)
            p.write_bytes(b"original")

            avant = inventaire_moteurs(racine)

            p.write_bytes(b"alteration")

            self.assertNotEqual(
                avant,
                inventaire_moteurs(racine)
            )

    def test_lien_interdit(self):
        with tempfile.TemporaryDirectory() as tmp:
            racine = Path(tmp)
            p = (
                racine /
                "node_modules/.prisma/client" /
                "libquery_engine-test.so.node"
            )

            p.parent.mkdir(parents=True)

            cible = racine / "temoin"
            cible.write_bytes(b"temoin")

            p.symlink_to(cible)

            with self.assertRaises(ValueError):
                inventaire_moteurs(racine)


if __name__ == "__main__":
    unittest.main()

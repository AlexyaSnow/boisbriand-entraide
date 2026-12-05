import tempfile
import unittest
import urllib.error

from pathlib import Path

from scripts.deploiement.temporisation import (
    disponible, enregistrer, delai_http,
    autorisation_temporisee
)


class TemporisationTests(unittest.TestCase):

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name) / "attente.json"

    def test_absence(self):
        self.assertTrue(disponible(self.p, 100))

    def test_attente(self):
        enregistrer(self.p, 200)
        self.assertFalse(disponible(self.p, 100))

    def test_expiration(self):
        enregistrer(self.p, 200)
        self.assertTrue(disponible(self.p, 200))

    def test_quota(self):
        e = urllib.error.HTTPError(
            "https://example.invalid",
            429, "quota",
            {"Retry-After": "1800"}, None
        )

        self.assertEqual(delai_http(e, 100), 1900)

    def test_reset(self):
        e = urllib.error.HTTPError(
            "https://example.invalid",
            403, "quota",
            {"X-RateLimit-Reset": "5000"}, None
        )

        self.assertEqual(delai_http(e, 100), 5030)

    def test_erreur_serveur(self):
        e = urllib.error.HTTPError(
            "https://example.invalid",
            503, "error", {}, None
        )

        self.assertEqual(delai_http(e, 100), 400)

    def test_refus_reseau(self):
        def erreur(active):
            raise OSError("reseau")

        self.assertEqual(
            autorisation_temporisee(
                self.p, "a" * 40, erreur
            ),
            ("a" * 40, "ATTENTE_RESEAU")
        )

        self.assertFalse(disponible(self.p))


if __name__ == "__main__":
    unittest.main()

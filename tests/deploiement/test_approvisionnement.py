import base64
import hashlib
import tempfile
import unittest

from pathlib import Path

from scripts.deploiement.approvisionnement import (
    qualifier, verifier_archive, SansRedirection
)


class ApprovisionnementTests(unittest.TestCase):

    def setUp(self):
        self.url = (
            "https://registry.npmjs.org/test/-/test.tgz"
        )
        self.integrite = (
            "sha512-" + base64.b64encode(
                hashlib.sha512(b"test").digest()
            ).decode()
        )

    def verrou(self, url=None, integrite=None):
        return {
            "packages": {
                "": {},
                "node_modules/test": {
                    "resolved": url or self.url,
                    "integrity": (
                        self.integrite
                        if integrite is None
                        else integrite
                    )
                }
            }
        }

    def test_ressource_valide(self):
        self.assertEqual(
            qualifier(self.verrou()),
            {self.url: self.integrite}
        )

    def test_origine_interdite(self):
        for url in (
            "http://registry.npmjs.org/test.tgz",
            "https://example.org/test.tgz",
            "https://registry.npmjs.org:443/test.tgz",
            "https://registry.npmjs.org/test.tgz?x=1"
        ):
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    qualifier(self.verrou(url=url))

    def test_integrite_invalide(self):
        for valeur in (
            "", "sha1-abc", "sha512-abc",
            "sha512-YQ=="
        ):
            with self.subTest(valeur=valeur):
                with self.assertRaises(ValueError):
                    qualifier(
                        self.verrou(integrite=valeur)
                    )

    def test_verrou_vide(self):
        with self.assertRaises(ValueError):
            qualifier({"packages": {}})

    def test_archive_valide(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "test.tgz"
            p.write_bytes(b"test")

            self.assertTrue(
                verifier_archive(p, self.integrite)
            )

    def test_archive_corrompue(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "test.tgz"
            p.write_bytes(b"alteration")

            self.assertFalse(
                verifier_archive(p, self.integrite)
            )

    def test_redirection_interdite(self):
        with self.assertRaises(ValueError):
            SansRedirection().redirect_request()


if __name__ == "__main__":
    unittest.main()

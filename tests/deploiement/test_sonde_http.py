import unittest

from unittest.mock import patch, MagicMock
from scripts.deploiement.systeme import sante_http


class SondeTests(unittest.TestCase):

    @patch("urllib.request.urlopen")
    def test_identification_agent(self, ouvrir):
        reponse = MagicMock()
        reponse.status = 200
        reponse.read.return_value = b'{"status":"ok"}'

        ouvrir.return_value.__enter__.return_value = reponse

        self.assertTrue(
            sante_http("https://example.invalid")
        )

        requete = ouvrir.call_args.args[0]

        self.assertEqual(
            requete.get_header("User-agent"),
            "Entraide-CD/1.0"
        )

    @patch("urllib.request.urlopen")
    def test_service_indisponible(self, ouvrir):
        ouvrir.side_effect = OSError("indisponible")

        self.assertFalse(
            sante_http("https://example.invalid")
        )

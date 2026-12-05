import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from scripts.deploiement.runtime import main


class RuntimeTests(unittest.TestCase):

    @patch("sys.argv", ["runtime"])
    def test_simulation(self):
        self.assertEqual(main(), 0)

    @patch("sys.argv", ["runtime", "--executer"])
    def test_activation_absente(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("pathlib.Path.home",
                       return_value=Path(tmp)):
                self.assertEqual(main(), 1)

    @patch("sys.argv", ["runtime", "--executer"])
    def test_activation_refusee(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            racine = home / "entraide-livraisons"
            racine.mkdir()

            (racine / "activation.json").write_text(
                '{"autorise":false}'
            )

            with patch("pathlib.Path.home",
                       return_value=home):
                self.assertEqual(main(), 1)

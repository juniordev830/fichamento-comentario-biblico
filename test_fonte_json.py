import json
from pathlib import Path
import subprocess
import sys
import unittest

from app import run


ROOT = Path(__file__).resolve().parent


class FonteJsonTest(unittest.TestCase):
    def test_exposes_only_validated_bibliographic_fields(self):
        fixture = {
            "autor": "Autor Exemplo", "obra": "Livro Fictício", "edicao": "2ª ed.",
            "ano": 2025, "pagina_inicial": 12, "pagina_final": 15,
            "referencia": "Filipenses 1:1", "parafrase": "Paráfrase fictícia",
            "avaliacao": "Observação privada fictícia", "questoes": ["Pergunta fictícia"],
            "palavras_chave": ["Chave fictícia"],
        }

        def cli(*args):
            return subprocess.run(
                [sys.executable, ROOT / "app.py", "-", "--fonte-json", *args],
                input=json.dumps(fixture), encoding="utf-8", capture_output=True, check=False,
            )

        selected = cli()
        self.assertEqual(selected.returncode, 0, selected.stderr)
        expected = run(fixture)
        self.assertEqual(json.loads(selected.stdout), {
            "fonte": expected["fonte"], "localizador": "p. 12–15",
        })
        self.assertEqual(cli("--coletanea").returncode, 2)
        fixture["avaliacao"] = ""
        bad = cli()
        self.assertEqual(bad.returncode, 2)
        self.assertFalse(bad.stdout)

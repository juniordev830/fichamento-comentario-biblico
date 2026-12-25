import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")


class QuestoesJsonTest(unittest.TestCase):
    def setUp(self):
        self.ficha = {
            "autor": "Autor Exemplo", "obra": "Obra fictícia", "edicao": "1ª",
            "ano": 2026, "pagina_inicial": 4, "referencia": "Fp 1:1",
            "parafrase": "Texto fictício", "avaliacao": "Nota fictícia",
            "palavras_chave": ["exemplo"],
        }

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, APP, "-", "--questoes-json", *args],
            input=json.dumps(self.ficha), encoding="utf-8",
            capture_output=True, check=False,
        )

    def test_exposes_only_questions_in_order(self):
        self.ficha["questoes"] = ["  E a oração? ", "Qual o contexto?", "E a oração?"]
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {"questoes": ["E a oração?", "Qual o contexto?"]})

    def test_optional_questions_produce_empty_list(self):
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {"questoes": []})

    def test_validation_publishes_no_output(self):
        self.ficha["questoes"] = ["Pergunta fictícia?"]
        self.ficha["avaliacao"] = ""
        result = self.cli()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")

    def test_cannot_mix_output_modes(self):
        result = self.cli("--fonte-json")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")

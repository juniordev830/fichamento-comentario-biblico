import json
from pathlib import Path
import subprocess
import sys
import tempfile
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
            capture_output=True, check=False, timeout=3,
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
        for modo in ("--fonte-json", "--markdown", "--coletanea", "--indice-json", "--contagem"):
            with self.subTest(modo=modo):
                result = self.cli(modo)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")

    def test_invalid_questions_do_not_disclose_private_content(self):
        self.ficha["questoes"] = ["\x00MARCADOR_PRIVADO"]
        result = self.cli()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("MARCADOR_PRIVADO", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_file_export_preserves_original_and_omits_other_fields(self):
        self.ficha["questoes"] = ["Como interpretar a passagem?"]
        with tempfile.TemporaryDirectory() as pasta:
            entrada = Path(pasta) / "ficha.json"
            original = json.dumps(self.ficha, ensure_ascii=False).encode("utf-8")
            entrada.write_bytes(original)
            result = subprocess.run(
                [sys.executable, APP, entrada, "--questoes-json"],
                encoding="utf-8", capture_output=True, check=False, timeout=3,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), {"questoes": self.ficha["questoes"]})
            self.assertEqual(result.stderr, "")
            self.assertEqual(entrada.read_bytes(), original)

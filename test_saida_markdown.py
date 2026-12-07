import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class ExportacaoCliTest(unittest.TestCase):
    def test_unicode_isolado_nao_quebra_exportacao_nem_imprime_parcial(self):
        ficha = json.loads((ROOT / "exemplo.json").read_text(encoding="utf-8"))
        comando = [sys.executable, "-X", "utf8", str(ROOT / "app.py"), "-"]
        for campo, valor in (("parafrase", "\ud800"), ("questoes", ["\udfff"])):
            invalida = dict(ficha, **{campo: valor})
            for args, dados in (([], invalida), (["--markdown"], invalida),
                                (["--coletanea"], [ficha, invalida])):
                with self.subTest(campo=campo, args=args):
                    resultado = subprocess.run(
                        [*comando, *args], input=json.dumps(dados).encode(),
                        capture_output=True, timeout=10,
                    )
                    self.assertEqual(resultado.returncode, 2)
                    self.assertEqual(resultado.stdout, b"")
                    self.assertNotIn(b"Traceback", resultado.stderr)
                    self.assertIn(b"Unicode", resultado.stderr)
                    if args == ["--coletanea"]:
                        self.assertIn(b"Ficha 2:", resultado.stderr)

    def test_exemplo_completo(self):
        comando = [sys.executable, "-X", "utf8", str(ROOT / "app.py"), str(ROOT / "exemplo.json")]
        dados = subprocess.check_output([*comando, '--markdown']).decode("utf-8")
        padrao = json.loads(subprocess.check_output(comando))
        self.assertEqual(dados, padrao['markdown'] + "\n")

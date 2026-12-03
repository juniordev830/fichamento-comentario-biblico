import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FICHA = json.loads((ROOT / "exemplo.json").read_text(encoding="utf-8"))


class ColetaneaTest(unittest.TestCase):
    def executar(self, dados, formato="--coletanea"):
        return subprocess.run(
            [sys.executable, str(ROOT / "app.py"), "-", formato],
            input=json.dumps(dados).encode("utf-8"), capture_output=True, check=False,
        )

    def test_reune_as_fichas_na_ordem_com_subtitulos(self):
        outra = dict(FICHA, referencia="Romanos 8:1", pagina_inicial=50, pagina_final=50)
        resultado = self.executar([FICHA, outra])
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        markdown = resultado.stdout.decode("utf-8")
        self.assertTrue(markdown.startswith("# Coletânea de fichamentos\n"))
        primeiro = markdown.index("## João 15:1–8\n")
        segundo = markdown.index("## Romanos 8:1\n")
        self.assertLess(primeiro, segundo)
        self.assertEqual(markdown.count("\n### Paráfrase\n"), 2)
        self.assertEqual(markdown.count("\n### Avaliação\n"), 2)

    def test_ficha_invalida_nao_produz_saida_parcial(self):
        resultado = self.executar([FICHA, dict(FICHA, pagina_final=1)])
        self.assertEqual(resultado.returncode, 2)
        self.assertEqual(resultado.stdout, b"")
        self.assertIn(b"Ficha 2:", resultado.stderr)

    def test_rejeita_objeto_e_lista_vazia(self):
        for dados in (FICHA, []):
            with self.subTest(dados=dados):
                resultado = self.executar(dados)
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, b"")
                self.assertIn(b"lista", resultado.stderr)

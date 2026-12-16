import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent


class EdicaoTest(unittest.TestCase):
    def consulta(self, *args, dados=None):
        ficha = json.loads((ROOT / "exemplo.json").read_text(encoding="utf-8"))
        base = [dict(ficha, edicao="1ª edição"), dict(ficha, edicao="2ª edição"),
                dict(ficha, edicao="2ª edição", ano=ficha["ano"] + 1)]
        return subprocess.run([sys.executable, str(ROOT / "app.py"), "-", *args],
                              input=json.dumps(base if dados is None else dados),
                              encoding="utf-8", capture_output=True)

    def test_edicao_inteira_normalizada_e_combinada_com_ano(self):
        r = self.consulta("--coletanea", "--edicao", " 2ª  EDICAO ", "--indice-json")
        self.assertEqual(r.returncode, 0, r.stderr)
        indice = json.loads(r.stdout)
        self.assertEqual([i["edicao"] for i in indice], ["2ª edição", "2ª edição"])
        r = self.consulta("--coletanea", "--edicao", "2ª edição", "--ano",
                          str(indice[0]["ano"]), "--contagem")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {"total_fichas": 1})
        r = self.consulta("--coletanea", "--edicao", "2ª")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Nenhuma ficha corresponde à edição.", r.stdout)

    def test_erro_sem_modo_ou_ficha_invalida_nao_gera_saida(self):
        fichas = [json.loads((ROOT / "exemplo.json").read_text(encoding="utf-8")),
                  {"edicao": "Outra edição"}]
        for args, entrada in ((("--edicao", "2ª edição"), None),
                              (("--coletanea", "--edicao", "\u0301"), None),
                              (("--coletanea", "--edicao", "2ª edição"), fichas)):
            with self.subTest(args=args):
                r = self.consulta(*args, dados=entrada)
                self.assertEqual(r.returncode, 2)
                self.assertEqual(r.stdout, "")

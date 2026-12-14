import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parent
EXEMPLO = json.loads((ROOT / "exemplo.json").read_text(encoding="utf-8"))


def cli(dados, *args):
    return subprocess.run(
        [sys.executable, str(ROOT / "app.py"), "-", *args],
        input=json.dumps(dados, ensure_ascii=False).encode("utf-8"),
        capture_output=True,
        timeout=10,
    )


class IndexacaoCliTest(unittest.TestCase):
    def test_indexa_listas_sem_repeticao_e_escapa_texto_no_markdown(self):
        dados = {
            **EXEMPLO,
            "palavras_chave": [" graça ", "fé", "graça"],
            "questoes": ["O que diz o [texto](exemplo)?\n**Compare**."],
        }
        resultado = cli(dados)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        ficha = json.loads(resultado.stdout)
        self.assertEqual(ficha["palavras_chave"], ["graça", "fé"])
        self.assertEqual(ficha["questoes"], ["O que diz o [texto](exemplo)?\n**Compare**."])
        self.assertIn("## Palavras-chave\n\n- graça\n- fé", ficha["markdown"])
        self.assertIn(
            r"- O que diz o \[texto\]\(exemplo\)? \*\*Compare\*\*\.",
            ficha["markdown"],
        )
        markdown = cli(dados, "--markdown")
        self.assertEqual(markdown.returncode, 0, markdown.stderr)
        self.assertEqual(markdown.stdout, (ficha["markdown"] + "\n").encode("utf-8"))

    def test_campos_ausentes_ou_vazios_nao_acrescentam_secoes(self):
        original = cli(EXEMPLO)
        self.assertEqual(original.returncode, 0, original.stderr)
        ficha = json.loads(original.stdout)
        self.assertEqual(set(ficha), {"fonte", "localizador", "markdown"})

        vazio = cli({**EXEMPLO, "palavras_chave": [], "questoes": []})
        self.assertEqual(vazio.returncode, 0, vazio.stderr)
        ficha_vazia = json.loads(vazio.stdout)
        self.assertEqual(ficha_vazia.pop("palavras_chave"), [])
        self.assertEqual(ficha_vazia.pop("questoes"), [])
        self.assertEqual(ficha_vazia, ficha)

    def test_recusa_campo_ou_item_invalido_sem_saida_parcial(self):
        for campo in ("palavras_chave", "questoes"):
            for valor in ("não é lista", None, ["   "], [False]):
                with self.subTest(campo=campo, valor=valor):
                    resultado = cli({**EXEMPLO, campo: valor}, "--markdown")
                    self.assertEqual(resultado.returncode, 2)
                    self.assertEqual(resultado.stdout, b"")
                    self.assertIn(campo.encode(), resultado.stderr)

    def test_filtra_ano_da_edicao_em_markdown_e_indice(self):
        atuais = [
            {**EXEMPLO, "ano": 2026, "autor": "Ana Ficção", "obra": "Primeira obra", "pagina_inicial": 10, "pagina_final": 11},
            {**EXEMPLO, "ano": 2025, "autor": "Ana Ficção", "obra": "Outra edição"},
            {**EXEMPLO, "ano": 2026, "autor": "Outra Pessoa", "obra": "Outra obra"},
            {**EXEMPLO, "ano": 2026, "autor": "Ana Ficção", "obra": "Segunda obra"},
        ]
        args = ["--coletanea", "--ano", "2026", "--autor", "ANA FICCAO"]
        markdown = cli(atuais, *args)
        self.assertEqual(markdown.returncode, 0, markdown.stderr)
        saida = markdown.stdout.decode("utf-8")
        self.assertLess(saida.index("Primeira obra"), saida.index("Segunda obra"))
        self.assertNotIn("Outra edição", saida)
        self.assertNotIn("Outra obra", saida)

        indice = cli(atuais, *args, "--indice-json")
        self.assertEqual(indice.returncode, 0, indice.stderr)
        registros = json.loads(indice.stdout)
        self.assertEqual([r["obra"] for r in registros], ["Primeira obra", "Segunda obra"])
        self.assertEqual([r["ano"] for r in registros], [2026, 2026])
        self.assertTrue(all("parafrase" not in r for r in registros))
        vazio = cli(atuais, "--coletanea", "--ano", "2024")
        self.assertEqual(vazio.returncode, 0, vazio.stderr)
        self.assertIn("Nenhuma ficha corresponde ao ano", vazio.stdout.decode("utf-8"))

    def test_ano_invalido_nao_publica_saida(self):
        for dados, args in (
            ([EXEMPLO], ("--coletanea", "--ano", "0")),
            ([EXEMPLO], ("--coletanea", "--ano", "2026.0")),
            (EXEMPLO, ("--ano", "2026")),
        ):
            with self.subTest(args=args):
                saida = cli(dados, *args)
                self.assertEqual(saida.returncode, 2)
                self.assertEqual(saida.stdout, b"")
                self.assertIn(b"--ano", saida.stderr)

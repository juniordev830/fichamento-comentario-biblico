import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")


def ficha(**changes):
    return dict({
        "autor": "Autora fictícia", "obra": "Obra inventada", "edicao": "Teste",
        "ano": 2040, "pagina_inicial": 1, "referencia": "Referência fictícia",
        "parafrase": "Paráfrase inventada.", "avaliacao": "Avaliação inventada.",
    }, **changes)


def cli(data, *args):
    return subprocess.run(
        [sys.executable, str(APP), "-", *args], input=json.dumps(data).encode(),
        capture_output=True, timeout=10,
    )


class CercasMarkdownCliTest(unittest.TestCase):
    def test_rejeita_cerca_aberta_em_ficha_e_coletanea_inteira(self):
        bad = "Trecho próprio\n   ````txt\nEXEMPLO FICTÍCIO\n```\n```` texto\n~~~"
        for data, options, field in (
            (ficha(parafrase=bad), (), b"parafrase"),
            (ficha(parafrase=bad), ("--markdown",), b"parafrase"),
            ([ficha(), ficha(avaliacao="Observação\n~~~\nTRECHO INVENTADO")],
             ("--coletanea",), b"Ficha 2: avaliacao"),
        ):
            with self.subTest(options=options):
                result = cli(data, *options)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertIn(field, result.stderr)
                self.assertNotIn(b"Traceback", result.stderr)
                self.assertNotIn(b"INVENTADO", result.stderr)

    def test_mantem_markdown_valido_sem_modificar_o_corpo(self):
        parafrase = "Conteúdo **próprio** e ```inline```\n\n    ```literal\n\n   ````txt\r\nConteúdo\r\n```\r\n```` segue como conteúdo\r\n`````"
        avaliacao = "~~~ linguagem\nAmostra\n~~~~"
        result = cli(ficha(parafrase=parafrase, avaliacao=avaliacao), "--markdown")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.endswith(
            (f"## Paráfrase\n\n{parafrase}\n\n## Avaliação\n\n{avaliacao}\n").encode()
        ))

    def test_preserva_indentacao_e_espacos_autorais_em_todas_as_saidas(self):
        parafrase = "    Detalhe fictício\n    Continuação fictícia"
        avaliacao = "Primeira linha com quebra explícita  \nÚltima linha  "
        item = ficha(parafrase=parafrase, avaliacao=avaliacao)
        for options in ((), ("--markdown",), ("--coletanea",)):
            with self.subTest(options=options):
                data = [item, ficha(referencia="Outra referência inventada")] if options == ("--coletanea",) else item
                result = cli(data, *options)
                self.assertEqual(result.returncode, 0, result.stderr)
                markdown = result.stdout.decode() if options else json.loads(result.stdout)["markdown"]
                self.assertIn(f"Paráfrase\n\n{parafrase}\n\n", markdown)
                self.assertIn(f"Avaliação\n\n{avaliacao}", markdown)

    def test_crases_indentadas_na_primeira_linha_sao_codigo_literal(self):
        for indentacao in ("    ", "\t"):
            with self.subTest(indentacao=indentacao):
                parafrase = f"{indentacao}```texto fictício\n{indentacao}continuação fictícia"
                result = cli(ficha(parafrase=parafrase), "--markdown")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(parafrase, result.stdout.decode())
                self.assertIn("## Avaliação", result.stdout.decode())

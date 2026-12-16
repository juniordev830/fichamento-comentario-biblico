import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FICHA = json.loads((ROOT / "exemplo.json").read_text(encoding="utf-8"))


class ColetaneaTest(unittest.TestCase):
    def executar(self, dados, formato="--coletanea", *opcoes):
        return subprocess.run(
            [sys.executable, str(ROOT / "app.py"), "-", formato, *opcoes],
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

    def test_recorte_por_palavra_chave_ignora_caixa_e_acentos(self):
        fichas = [
            dict(FICHA, referencia="João 1:1", palavras_chave=["Oração"]),
            dict(FICHA, referencia="João 2:1", palavras_chave=["oração comunitária"]),
            dict(FICHA, referencia="João 3:1", palavras_chave=[" ORAÇÃO ", "oracao"]),
            dict(FICHA, referencia="João 4:1"),
        ]
        resultado = self.executar(fichas, "--coletanea", "--palavra-chave", " oracao ")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        documento = resultado.stdout.decode("utf-8")
        self.assertLess(documento.index("## João 1:1"), documento.index("## João 3:1"))
        self.assertNotIn("## João 2:1", documento)
        self.assertNotIn("## João 4:1", documento)
        self.assertEqual(documento.count("### Paráfrase"), 2)

    def test_recorte_sem_correspondencia_ou_com_ficha_invalida(self):
        resultado = self.executar([FICHA], "--coletanea", "--palavra-chave", "ausente")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Nenhuma ficha", resultado.stdout.decode("utf-8"))
        invalida = self.executar([FICHA, dict(FICHA, pagina_inicial=0)], "--coletanea", "--palavra-chave", "ausente")
        self.assertEqual(invalida.returncode, 2)
        self.assertEqual(invalida.stdout, b"")
        self.assertIn(b"Ficha 2:", invalida.stderr)

    def test_recusa_filtro_vazio_ou_fora_da_coletanea(self):
        for formato in (("--palavra-chave", "oração"), ("--coletanea", "--palavra-chave", " ")):
            resultado = self.executar([FICHA], *formato)
            self.assertEqual(resultado.returncode, 2)
            self.assertEqual(resultado.stdout, b"")
            self.assertIn(b"palavra-chave", resultado.stderr)

    def test_recusa_filtros_formados_apenas_por_acentos_soltos(self):
        for opcao in ("--palavra-chave", "--referencia", "--autor", "--obra"):
            for termo in ("\u0301", "\u0301 \u0300"):
                with self.subTest(opcao=opcao, termo=termo):
                    resultado = self.executar([FICHA], "--coletanea", opcao, termo)
                    self.assertEqual(resultado.returncode, 2)
                    self.assertEqual(resultado.stdout, b"")
                    self.assertIn(opcao.encode(), resultado.stderr)

    def test_identifica_referencias_repetidas_na_ordem_original(self):
        fichas = [
            dict(FICHA, referencia="Passagem de teste", autor="Autor Alfa"),
            dict(FICHA, referencia="Outra passagem", autor="Autor Beta"),
            dict(FICHA, referencia="  Passagem   de teste  ", autor="Autor Gama"),
        ]
        resultado = self.executar(fichas)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        documento = resultado.stdout.decode("utf-8")
        titulos = [linha for linha in documento.splitlines() if linha.startswith("## ")]
        self.assertEqual(titulos, [
            "## Passagem de teste (ficha 1 de 2)",
            "## Outra passagem",
            "## Passagem de teste (ficha 2 de 2)",
        ])
        limite = documento.index("## Outra passagem")
        self.assertIn("Autor Alfa", documento[:limite])
        self.assertIn("Autor Gama", documento[limite:])

    def test_numeracao_considera_apenas_fichas_filtradas(self):
        fichas = [
            dict(FICHA, referencia="Passagem de teste", palavras_chave=["um", "dois"]),
            dict(FICHA, referencia="Passagem de teste", palavras_chave=["dois"]),
            dict(FICHA, referencia="Passagem de teste", palavras_chave=["três"]),
        ]
        for filtro, esperado in (
            ("um", ["## Passagem de teste"]),
            ("dois", ["## Passagem de teste (ficha 1 de 2)",
                      "## Passagem de teste (ficha 2 de 2)"]),
        ):
            with self.subTest(filtro=filtro):
                resultado = self.executar(fichas, "--coletanea", "--palavra-chave", filtro)
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
                titulos = [linha for linha in resultado.stdout.decode("utf-8").splitlines()
                           if linha.startswith("## ")]
                self.assertEqual(titulos, esperado)

    def test_filtro_por_referencia_completa_combina_com_palavra_chave(self):
        fichas = [
            dict(FICHA, referencia="João 1:1", autor="Alpha", palavras_chave=["graça"]),
            dict(FICHA, referencia="João 1:10", autor="Beta", palavras_chave=["graça"]),
            dict(FICHA, referencia="JOÃO   1:1", autor="Gama", palavras_chave=["oração"]),
        ]
        args = ("--coletanea", "--referencia", " joao 1:1 ")
        todas = self.executar(fichas, *args)
        self.assertEqual(todas.returncode, 0, todas.stderr)
        self.assertIn(b"Alpha", todas.stdout)
        self.assertIn(b"Gama", todas.stdout)
        self.assertNotIn(b"Beta", todas.stdout)
        filtradas = self.executar(fichas, *args, "--palavra-chave", "graca")
        self.assertEqual(filtradas.returncode, 0, filtradas.stderr)
        self.assertIn(b"Alpha", filtradas.stdout)
        self.assertNotIn(b"Gama", filtradas.stdout)

    def test_referencia_sem_correspondencia_e_ficha_invalida_nao_selecionada(self):
        args = ("--coletanea", "--referencia", "Salmos 1")
        vazio = self.executar([FICHA], *args)
        self.assertEqual(vazio.returncode, 0, vazio.stderr)
        self.assertIn("Nenhuma ficha corresponde à referência.", vazio.stdout.decode("utf-8"))
        invalido = self.executar([FICHA, dict(FICHA, pagina_inicial=0)], *args)
        self.assertEqual(invalido.returncode, 2)
        self.assertEqual(invalido.stdout, b"")
        self.assertIn(b"Ficha 2:", invalido.stderr)

    def test_recusa_referencia_sem_coletanea_ou_sem_texto(self):
        for args in (("--referencia", "João 1:1"),
                     ("--coletanea", "--referencia", " "),
                     ("--coletanea", "--referencia", "\u0301")):
            with self.subTest(args=args):
                resultado = self.executar([FICHA], *args)
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, b"")
                self.assertIn(b"--referencia", resultado.stderr)

    def test_autor_completo_combina_com_referencia_e_palavra_chave(self):
        fichas = [
            dict(FICHA, autor="Cláudia  Ramos", palavras_chave=["fé"], parafrase="Primeiro marcador"),
            dict(FICHA, autor="Cláudia Ramos Silva", palavras_chave=["fé"]),
            dict(FICHA, autor="Cláudia Ramos", palavras_chave=["oração"]),
            dict(FICHA, autor="Claudia Ramos", palavras_chave=["fé"], referencia="Salmos 1:1"),
        ]
        resultado = self.executar(
            fichas, "--coletanea", "--autor", " CLAUDIA RAMOS ",
            "--referencia", FICHA["referencia"], "--palavra-chave", "fe",
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        markdown = resultado.stdout.decode("utf-8")
        self.assertIn("Primeiro marcador", markdown)
        self.assertNotIn("Ramos Silva", markdown)
        self.assertNotIn("Salmos 1:1", markdown)
        self.assertNotIn("(ficha 1 de 2)", markdown)

    def test_autor_ausente_e_ficha_invalida_fora_do_filtro(self):
        args = ("--coletanea", "--autor", "Outro autor")
        resultado = self.executar([FICHA], *args)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Nenhuma ficha corresponde ao autor.", resultado.stdout.decode("utf-8"))
        invalida = self.executar([FICHA, dict(FICHA, pagina_inicial=0)], *args)
        self.assertEqual(invalida.returncode, 2)
        self.assertEqual(invalida.stdout, b"")
        self.assertIn(b"Ficha 2:", invalida.stderr)

    def test_recusa_autor_sem_coletanea_ou_sem_texto(self):
        for args in (("--markdown", "--autor", "Autor"),
                     ("--coletanea", "--autor", " "),
                     ("--coletanea", "--autor", "\u0301")):
            with self.subTest(args=args):
                resultado = self.executar([FICHA], *args)
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, b"")
                self.assertIn(b"--autor", resultado.stderr)

    def test_obra_completa_combina_com_os_demais_filtros(self):
        fichas = [
            dict(FICHA, obra="Lições  da Fé", autor="Ana Exemplo", palavras_chave=["oração"]),
            dict(FICHA, obra="Lições da Fé: Volume 2", autor="Ana Exemplo", palavras_chave=["oração"]),
            dict(FICHA, obra="Lições da Fé", autor="Outro Autor", palavras_chave=["oração"]),
            dict(FICHA, obra="Lições da Fé", autor="Ana Exemplo", palavras_chave=["graça"]),
            dict(FICHA, obra="Lições da Fé", autor="Ana Exemplo", referencia="Salmos 1:1", palavras_chave=["oração"]),
        ]
        resultado = self.executar(
            fichas, "--coletanea", "--obra", " LICOES DA FE ",
            "--autor", "Ana Exemplo", "--referencia", FICHA["referencia"],
            "--palavra-chave", "oracao",
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        markdown = resultado.stdout.decode("utf-8")
        self.assertIn("Lições da Fé", markdown)
        self.assertNotIn("Volume 2", markdown)
        self.assertEqual(markdown.count("\n### Paráfrase\n"), 1)
        self.assertNotIn("(ficha 1 de", markdown)

    def test_obra_ausente_e_ficha_invalida_fora_do_filtro(self):
        args = ("--coletanea", "--obra", "Outra obra")
        resultado = self.executar([FICHA], *args)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Nenhuma ficha corresponde à obra.", resultado.stdout.decode("utf-8"))
        invalido = self.executar([FICHA, dict(FICHA, pagina_inicial=0)], *args)
        self.assertEqual(invalido.returncode, 2)
        self.assertEqual(invalido.stdout, b"")
        self.assertIn(b"Ficha 2:", invalido.stderr)

    def test_recusa_obra_sem_coletanea_ou_sem_texto(self):
        for args in (("--markdown", "--obra", "Obra"),
                     ("--coletanea", "--obra", " "),
                     ("--coletanea", "--obra", "\u0301")):
            with self.subTest(args=args):
                resultado = self.executar([FICHA], *args)
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, b"")
                self.assertIn(b"--obra", resultado.stderr)

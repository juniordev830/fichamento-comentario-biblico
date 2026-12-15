import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")


def ficha(**alteracoes):
    return {
        "referencia": "João 15:1–8",
        "autor": "Ana Exemplo",
        "obra": "Lições da Fé",
        "edicao": "2ª edição",
        "ano": 2026,
        "pagina_inicial": 23,
        "parafrase": "Paráfrase particular.",
        "avaliacao": "Avaliação particular.",
        "palavras_chave": ["oração"],
        "questoes": ["Questão particular?"],
        **alteracoes,
    }


class IndiceJsonTest(unittest.TestCase):
    def executar(self, entrada, *opcoes):
        return subprocess.run(
            [sys.executable, str(APP), "-", *opcoes],
            input=json.dumps(entrada, ensure_ascii=False),
            encoding="utf-8", capture_output=True, timeout=10,
        )

    def test_exporta_somente_metadados_em_ordem_sem_perder_duplicatas(self):
        selecionada = ficha(referencia=" João 15:1–8 ", pagina_inicial=24, pagina_final=26)
        resultado = self.executar(
            [selecionada, ficha(obra="Outra obra"), ficha(), selecionada],
            "--coletanea", "--indice-json", "--autor", "ana exemplo",
            "--obra", "LICOES DA FE", "--referencia", "Joao 15:1–8",
            "--palavra-chave", "ORACAO",
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        comum = {
            "referencia": "João 15:1–8",
            "autor": "Ana Exemplo",
            "obra": "Lições da Fé",
            "edicao": "2ª edição",
            "ano": 2026,
        }
        intervalo = dict(comum, pagina_inicial=24, pagina_final=26)
        self.assertEqual(json.loads(resultado.stdout), [
            intervalo, dict(comum, pagina_inicial=23, pagina_final=23), intervalo,
        ])

    def test_sem_correspondencias_devolve_lista_vazia(self):
        resultado = self.executar(
            [ficha()], "--coletanea", "--indice-json", "--obra", "Outra obra",
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(resultado.stdout), [])

    def test_ficha_oculta_invalida_impede_saida_parcial(self):
        resultado = self.executar(
            [ficha(), ficha(autor="Outra pessoa", pagina_final=1)],
            "--coletanea", "--indice-json", "--autor", "Ana Exemplo",
        )
        self.assertEqual(resultado.returncode, 2)
        self.assertEqual(resultado.stdout, "")
        self.assertIn("Ficha 2", resultado.stderr)

    def test_exige_coletanea(self):
        resultado = self.executar(ficha(), "--indice-json")
        self.assertEqual(resultado.returncode, 2)
        self.assertEqual(resultado.stdout, "")
        self.assertIn("--indice-json exige o modo --coletanea.", resultado.stderr)

    def test_intervalo_inclusivo_de_ano_combina_filtros_e_preserva_ordem(self):
        dados = [ficha(ano=2026), ficha(ano=2022), ficha(ano=2023),
                 ficha(ano=2024, autor="Outra pessoa"), ficha(ano=2027)]
        resultado = self.executar(dados, "--coletanea", "--indice-json",
                                  "--ano-entre", "2023", "2026", "--autor", "Ana Exemplo")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual([item["ano"] for item in json.loads(resultado.stdout)], [2026, 2023])
        for opcoes in (("--coletanea", "--ano-entre", "2026", "2023"),
                       ("--coletanea", "--ano-entre", "0", "2026"),
                       ("--coletanea", "--ano-entre", "2023", "2026", "--ano", "2024"),
                       ("--ano-entre", "2023", "2026")):
            erro = self.executar(dados, *opcoes)
            self.assertEqual(erro.returncode, 2)
            self.assertEqual(erro.stdout, "")

    def test_contagem_preserva_filtros_repeticoes_e_nao_exibe_fichas(self):
        dados = [ficha(), ficha(), ficha(ano=2025), ficha(autor="Outra pessoa")]
        opcoes = ("--coletanea", "--contagem", "--ano", "2026", "--autor", "Ana Exemplo")
        resultado = self.executar(dados, *opcoes)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(resultado.stdout), {"total_fichas": 2})
        vazio = self.executar(dados, "--coletanea", "--contagem", "--obra", "Ausente")
        self.assertEqual(vazio.returncode, 0, vazio.stderr)
        self.assertEqual(json.loads(vazio.stdout), {"total_fichas": 0})
        invalido = self.executar(dados + [ficha(ano=2025, pagina_final=1)], *opcoes)
        self.assertEqual(invalido.returncode, 2)
        self.assertEqual(invalido.stdout, "")
        self.assertIn("Ficha 5", invalido.stderr)

    def test_contagem_exige_coletanea_e_nao_combina_com_indice(self):
        for opcoes in (("--contagem",), ("--coletanea", "--contagem", "--indice-json")):
            with self.subTest(opcoes=opcoes):
                resultado = self.executar([ficha()], *opcoes)
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, "")

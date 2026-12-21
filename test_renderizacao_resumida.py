import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from app import coletanea, run


class RenderizacaoResumidaTest(TestCase):
    def setUp(self):
        self.ficha = json.loads(Path(__file__).with_name("exemplo.json").read_text(encoding="utf-8"))

    def test_indice_bibliografico_nao_renderiza_markdown(self):
        with patch("app.texto_markdown", side_effect=AssertionError("Markdown desnecessário")):
            indice = coletanea([self.ficha], indice_json=True)
        self.assertEqual(indice[0]["referencia"], self.ficha["referencia"])
        self.assertNotIn("parafrase", indice[0])

    def test_resumo_valida_o_texto_mesmo_sem_renderizar(self):
        self.ficha["avaliacao"] = "```python\nsem fechamento"
        with self.assertRaisesRegex(ValueError, "Ficha 1: avaliacao"):
            coletanea([self.ficha], indice_json=True)

    def test_exportacao_integral_preserva_markdown(self):
        self.assertIn("## Avaliação", run(self.ficha)["markdown"])

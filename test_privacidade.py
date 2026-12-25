"""Regressões da fronteira de leitura e diagnósticos da CLI."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
EXEMPLO = (ROOT / "exemplo.json").read_bytes()


def cli(entrada, *args, dados=None):
    return subprocess.run([sys.executable, str(ROOT / "app.py"), str(entrada), *args],
                          input=dados, capture_output=True, timeout=3)


class PrivacidadeTest(unittest.TestCase):
    def erro_privado(self, result):
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertNotIn(b"MARCADOR_PRIVADO", result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)

    def test_chave_repetida_e_caminho_nao_vazam(self):
        self.erro_privado(cli("-", dados=b'{"MARCADOR_PRIVADO":1,"MARCADOR_PRIVADO":2}'))
        self.erro_privado(cli("MARCADOR_PRIVADO/inexistente.json"))

    def test_utf8_invalido_e_controles(self):
        self.erro_privado(cli("-", dados=b'\xffMARCADOR_PRIVADO'))
        for controle in ("\x00", "\x1b", "\x7f", "\x85"):
            with self.subTest(controle=repr(controle)):
                ficha = json.loads(EXEMPLO)
                ficha["parafrase"] += controle + "MARCADOR_PRIVADO"
                self.erro_privado(cli("-", "--fonte-json", dados=json.dumps(ficha).encode()))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFO POSIX")
    def test_arquivos_especiais_nao_bloqueiam(self):
        with tempfile.TemporaryDirectory() as pasta:
            base = Path(pasta)
            fifo = base / "MARCADOR_PRIVADO.fifo"
            os.mkfifo(fifo)
            self.erro_privado(cli(fifo))
            arquivo = base / "dados.json"
            arquivo.write_bytes(EXEMPLO)
            link = base / "MARCADOR_PRIVADO.json"
            link.symlink_to(arquivo)
            self.erro_privado(cli(link))
            self.assertEqual(arquivo.read_bytes(), EXEMPLO)

    def test_limites_exatos_entrada_e_coletanea(self):
        for tamanho in (999_999, 1_000_000, 1_000_001):
            resultado = cli("-", "--fonte-json", dados=EXEMPLO.ljust(tamanho))
            self.assertEqual(resultado.returncode, 0 if tamanho <= 1_000_000 else 2)
        for quantidade in (199, 200, 201):
            entrada = json.dumps([json.loads(EXEMPLO)] * quantidade).encode()
            resultado = cli("-", "--coletanea", "--contagem", dados=entrada)
            self.assertEqual(resultado.returncode, 0 if quantidade <= 200 else 2)
            if quantidade <= 200:
                self.assertEqual(json.loads(resultado.stdout), {"total_fichas": quantidade})

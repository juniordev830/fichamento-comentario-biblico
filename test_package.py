"""Verifica que o pacote distribui a mesma suíte de regressão do checkout."""
from io import BytesIO
from unittest import TestCase
from zipfile import ZipFile

from tools.package import construir, PREFIX, ROOT


class PackageTest(TestCase):
    def test_distribui_todos_os_testes_descobertos(self):
        esperados = {arquivo.name for arquivo in ROOT.glob("test_*.py")}
        with ZipFile(BytesIO(construir())) as pacote:
            distribuidos = {
                nome.removeprefix(f"{PREFIX}/")
                for nome in pacote.namelist()
                if nome.startswith(f"{PREFIX}/test_") and nome.endswith(".py")
            }
            self.assertEqual(distribuidos, esperados)
            for nome in esperados:
                self.assertEqual(
                    pacote.read(f"{PREFIX}/{nome}"), (ROOT / nome).read_bytes()
                )

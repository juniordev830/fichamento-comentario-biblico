"""Produce a versioned, reproducible source ZIP from an explicit manifest."""
import argparse
import hashlib
import io
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.1.0"
PREFIX = f"fichamento-comentario-biblico-{VERSION}"
FILES = (
    "LICENSE", "README.md", "app.py", "exemplo.json",
    "docs/ENGENHARIA_REVERSA.md",
    "docs/specs/001-coletanea-por-palavra.md",
    "docs/specs/cercas-markdown-nos-campos.md",
    "docs/specs/referencias-repetidas-coletanea.md",
    "docs/DISTRIBUICAO.md",
    "test_app.py", "test_cercas_markdown.py", "test_coletanea.py",
    "test_edicao.py", "test_fonte_json.py", "test_indexacao_cli.py",
    "test_indice_json.py", "test_json_size_limit.py", "test_package.py",
    "test_privacidade.py", "test_questoes_json.py",
    "test_renderizacao_resumida.py", "test_saida_markdown.py",
    "test_stdin.py", "test_validation.py",
    "tools/package.py", "tools/benchmark.py",
)


def construir():
    buffer = io.BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_STORED) as arquivo:
        for nome in sorted(FILES):
            fonte = ROOT / nome
            if fonte.is_symlink() or not fonte.is_file():
                raise ValueError(f"Manifesto inválido: {nome}")
            item = ZipInfo(f"{PREFIX}/{nome}", date_time=(2026, 12, 24, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            arquivo.writestr(item, fonte.read_bytes())
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()
    dados = construir()
    with args.saida.open("xb") as destino:
        destino.write(dados)
    print(f"{len(dados)} bytes; SHA-256 {hashlib.sha256(dados).hexdigest()}")


if __name__ == "__main__":
    main()

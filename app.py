'Monte uma ficha de pesquisa com edição, página, paráfrase e sua avaliação.'

from collections import Counter
import re
import unicodedata


def texto(value, *, preservar_espacos=False):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Use texto não vazio.")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as erro:
        raise ValueError("Texto contém caracteres Unicode inválidos.") from erro
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", value):
        raise ValueError("Texto contém caracteres de controle não permitidos.")
    return value if preservar_espacos else value.strip()


def lista_de_textos(valor, campo):
    if not isinstance(valor, list) or any(
        not isinstance(item, str) or not item.strip() for item in valor
    ):
        raise ValueError(f"{campo} deve ser uma lista de textos não vazios.")
    return list(dict.fromkeys(texto(item) for item in valor))


def inteiro(value, minimo=0):
    if type(value) is not int or value < minimo:
        raise ValueError(f"Use um número inteiro a partir de {minimo}.")
    return value


def texto_markdown(value):
    """Preserva metadados como texto em uma única linha do documento."""
    uma_linha = " ".join(value.split())
    return re.sub(r"([\\`*_{}\[\]()<>#+!|~&.\-])", r"\\\1", uma_linha)


CERCA_MARKDOWN = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def texto_com_cercas_fechadas(value, campo):
    """Check fences in the body that will be inserted into a larger document."""
    corpo = texto(value, preservar_espacos=True)
    abertura = None
    for numero, linha in enumerate(re.split(r"\r\n?|\n", corpo), 1):
        cerca = CERCA_MARKDOWN.fullmatch(linha)
        if cerca is None:
            continue
        sinais, resto = cerca.groups()
        if abertura is None:
            if sinais[0] != "`" or "`" not in resto:
                abertura = (sinais, numero)
        elif sinais[0] == abertura[0][0] and len(sinais) >= len(abertura[0]) and not resto.strip(" \t"):
            abertura = None
    if abertura is not None:
        raise ValueError(f"{campo}: bloco de código da linha {abertura[1]} não foi fechado no campo.")
    return corpo


def run(data, *, nivel=1, incluir_markdown=True):
    if not isinstance(data, dict):
        raise ValueError("A entrada deve ser um objeto JSON.")
    inicio = inteiro(data["pagina_inicial"], 1)
    fim = inteiro(data.get("pagina_final", inicio), inicio)
    pagina = f"p. {inicio}" if inicio == fim else f"p. {inicio}–{fim}"
    ano = inteiro(data["ano"], 1)
    fonte = f"{texto(data['autor'])}. {texto(data['obra'])}. {texto(data['edicao'])}, {ano}, {pagina}."
    referencia = texto(data["referencia"])
    parafrase = texto_com_cercas_fechadas(data["parafrase"], "parafrase")
    avaliacao = texto_com_cercas_fechadas(data["avaliacao"], "avaliacao")
    resultado = {"fonte": fonte, "localizador": pagina}
    if incluir_markdown:
        titulo = "#" * nivel
        secao = "#" * (nivel + 1)
        markdown = (
            f"{titulo} {texto_markdown(referencia)}\n\n{texto_markdown(fonte)}"
            f"\n\n{secao} Paráfrase\n\n{parafrase}\n\n{secao} Avaliação\n\n{avaliacao}"
        )
    extras = {}
    for campo, rotulo in (("palavras_chave", "Palavras-chave"), ("questoes", "Questões de pesquisa")):
        if campo not in data:
            continue
        itens = lista_de_textos(data[campo], campo)
        extras[campo] = itens
        if incluir_markdown and itens:
            marcadores = "\n".join(f"- {texto_markdown(item)}" for item in itens)
            markdown += f"\n\n{secao} {rotulo}\n\n{marcadores}"
    if incluir_markdown:
        resultado["markdown"] = markdown
    resultado.update(extras)
    return resultado


def chave_de_busca(value):
    normalizado = unicodedata.normalize("NFD", texto(value).casefold())
    sem_acentos = "".join(caractere for caractere in normalizado if not unicodedata.combining(caractere))
    return " ".join(sem_acentos.split())


def coletanea(dados, *, palavra_chave=None, referencia=None, autor=None, obra=None, edicao=None, ano=None, ano_entre=None, indice_json=False):
    if not isinstance(dados, list) or not 1 <= len(dados) <= 200:
        raise ValueError("Use uma lista de 1 a 200 fichas.")
    filtro = None if palavra_chave is None else chave_de_busca(palavra_chave)
    if filtro == "":
        raise ValueError("--palavra-chave exige um texto não vazio após normalização.")
    referencia_busca = None if referencia is None else chave_de_busca(referencia)
    if referencia_busca == "":
        raise ValueError("--referencia exige um texto não vazio após normalização.")
    autor_busca = None if autor is None else chave_de_busca(autor)
    if autor_busca == "":
        raise ValueError("--autor exige um texto não vazio após normalização.")
    obra_busca = None if obra is None else chave_de_busca(obra)
    if obra_busca == "":
        raise ValueError("--obra exige um texto não vazio após normalização.")
    edicao_busca = None if edicao is None else chave_de_busca(edicao)
    if edicao_busca == "":
        raise ValueError("--edicao exige um texto não vazio após normalização.")
    ano_busca = None if ano is None else inteiro(ano, 1)
    if ano_entre is not None:
        primeiro, ultimo = (inteiro(valor, 1) for valor in ano_entre)
        if ano_busca is not None or primeiro > ultimo:
            raise ValueError("Use --ano ou um intervalo --ano-entre em ordem crescente.")
    fichas = []
    for indice, ficha in enumerate(dados, 1):
        try:
            validada = run(ficha, nivel=2, incluir_markdown=not indice_json)
            if referencia_busca is not None and chave_de_busca(ficha["referencia"]) != referencia_busca:
                continue
            if autor_busca is not None and chave_de_busca(ficha["autor"]) != autor_busca:
                continue
            if obra_busca is not None and chave_de_busca(ficha["obra"]) != obra_busca:
                continue
            if edicao_busca is not None and chave_de_busca(ficha["edicao"]) != edicao_busca:
                continue
            if ano_busca is not None and ficha["ano"] != ano_busca:
                continue
            if ano_entre is not None and not primeiro <= ficha["ano"] <= ultimo:
                continue
            if filtro is not None and not any(
                chave_de_busca(item) == filtro for item in validada.get("palavras_chave", [])
            ):
                continue
            if indice_json:
                inicio = ficha["pagina_inicial"]
                fichas.append({
                    **{campo: texto(ficha[campo]) for campo in ("referencia", "autor", "obra", "edicao")},
                    "ano": ficha["ano"],
                    "pagina_inicial": inicio,
                    "pagina_final": ficha.get("pagina_final", inicio),
                })
            else:
                titulo, quebra, corpo = validada["markdown"].partition("\n")
                fichas.append((titulo, quebra + corpo))
        except (KeyError, ValueError) as erro:
            raise ValueError(f"Ficha {indice}: {erro}") from erro

    if indice_json:
        return fichas

    documento = ["# Coletânea de fichamentos"]
    totais = Counter(titulo for titulo, _ in fichas)
    ocorrencias = Counter()
    for titulo, corpo in fichas:
        total = totais[titulo]
        if total > 1:
            ocorrencias[titulo] += 1
            titulo += f" (ficha {ocorrencias[titulo]} de {total})"
        documento.append(titulo + corpo)
    if not fichas:
        if sum(valor is not None for valor in (referencia_busca, filtro, autor_busca, obra_busca, edicao_busca, ano_busca, ano_entre)) > 1:
            documento.append("Nenhuma ficha corresponde aos filtros informados.")
        elif ano_entre is not None:
            documento.append("Nenhuma ficha corresponde ao intervalo de anos.")
        elif ano_busca is not None:
            documento.append("Nenhuma ficha corresponde ao ano.")
        elif edicao_busca is not None:
            documento.append("Nenhuma ficha corresponde à edição.")
        elif obra_busca is not None:
            documento.append("Nenhuma ficha corresponde à obra.")
        elif autor_busca is not None:
            documento.append("Nenhuma ficha corresponde ao autor.")
        elif referencia_busca is not None:
            documento.append("Nenhuma ficha corresponde à referência.")
        else:
            documento.append("Nenhuma ficha corresponde à palavra-chave.")
    return "\n\n".join(documento)


import argparse
import os
import stat
import sys
import json
from pathlib import Path


def objeto_sem_campos_repetidos(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("Campo JSON repetido.")
        objeto[chave] = valor
    return objeto


def rejeitar_constante_json(constante):
    raise ValueError(f"Constante numérica inválida em JSON: {constante}.")


MAX_JSON_BYTES = 1_000_000


def ler_entrada(caminho):
    """Limita a leitura e não segue links finais nem bloqueia em FIFOs POSIX."""
    if caminho == "-":
        return sys.stdin.buffer.read(MAX_JSON_BYTES + 1)
    path = Path(caminho)
    antes = path.lstat()
    if not stat.S_ISREG(antes.st_mode):
        raise ValueError("A entrada deve ser um arquivo regular ou stdin.")
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags)
    try:
        aberto = os.fstat(fd)
        if not stat.S_ISREG(aberto.st_mode) or (antes.st_dev, antes.st_ino) != (aberto.st_dev, aberto.st_ino):
            raise ValueError("Arquivo de entrada alterado antes da leitura.")
        with os.fdopen(fd, "rb", closefd=False) as source:
            return source.read(MAX_JSON_BYTES + 1)
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", help="Arquivo JSON com os dados ou - para a entrada padrão")
    formatos = parser.add_mutually_exclusive_group()
    formatos.add_argument("--coletanea", action="store_true", help="Exportar uma lista de fichas em um Markdown")
    formatos.add_argument("--markdown", action="store_true", help="Exportar a ficha de leitura em MARKDOWN")
    formatos.add_argument("--fonte-json", action="store_true", help="Mostrar só a fonte e o localizador de uma ficha")
    formatos.add_argument("--questoes-json", action="store_true",
                          help="Exportar só as questões de pesquisa de uma ficha")
    parser.add_argument("--palavra-chave", help="Filtrar a coletânea por uma palavra-chave completa")
    parser.add_argument("--referencia", help="Filtrar a coletânea por uma referência completa")
    parser.add_argument("--autor", help="Filtrar a coletânea pelo nome completo de um autor")
    parser.add_argument("--obra", help="Filtrar a coletânea pelo título completo da obra")
    parser.add_argument("--edicao", help="Filtrar a coletânea pelo texto completo da edição")
    anos = parser.add_mutually_exclusive_group()
    anos.add_argument("--ano", type=int, help="Filtrar a coletânea pelo ano exato da edição")
    anos.add_argument("--ano-entre", nargs=2, type=int, metavar=("INÍCIO", "FIM"),
                      help="Filtrar a coletânea por um intervalo inclusivo de anos da edição")
    saidas_coletanea = parser.add_mutually_exclusive_group()
    saidas_coletanea.add_argument("--contagem", action="store_true", help="Exportar só o total de fichas após os filtros")
    saidas_coletanea.add_argument("--indice-json", action="store_true", help="Exportar somente os dados bibliográficos da coletânea")
    args = parser.parse_args()
    if args.contagem and not args.coletanea:
        parser.error("--contagem exige o modo --coletanea.")
    if args.indice_json and not args.coletanea:
        parser.error("--indice-json exige o modo --coletanea.")

    if args.palavra_chave is not None and (not args.coletanea or not args.palavra_chave.strip()):
        parser.error("--palavra-chave exige um texto não vazio e o modo --coletanea.")

    if args.referencia is not None and (not args.coletanea or not args.referencia.strip()):
        parser.error("--referencia exige um texto não vazio e o modo --coletanea.")

    if args.autor is not None and (not args.coletanea or not args.autor.strip()):
        parser.error("--autor exige um texto não vazio e o modo --coletanea.")

    if args.obra is not None and (not args.coletanea or not args.obra.strip()):
        parser.error("--obra exige um texto não vazio e o modo --coletanea.")

    if args.edicao is not None and (not args.coletanea or not args.edicao.strip()):
        parser.error("--edicao exige um texto não vazio e o modo --coletanea.")

    if args.ano is not None and (not args.coletanea or args.ano < 1):
        parser.error("--ano exige um inteiro positivo e o modo --coletanea.")

    if args.ano_entre is not None and not args.coletanea:
        parser.error("--ano-entre exige o modo --coletanea.")

    try:
        raw = ler_entrada(args.entrada)
        if len(raw) > MAX_JSON_BYTES:
            raise ValueError("JSON excede o limite de 1 MB.")
        data = json.loads(
            raw.decode("utf-8-sig"),
                object_pairs_hook=objeto_sem_campos_repetidos,
                parse_constant=rejeitar_constante_json,
            )
        if args.coletanea:
            result = coletanea(
                data, palavra_chave=args.palavra_chave, referencia=args.referencia,
                autor=args.autor, obra=args.obra, edicao=args.edicao, ano=args.ano, ano_entre=args.ano_entre,
                indice_json=args.indice_json or args.contagem,
            )
        else:
            result = run(data, incluir_markdown=not (args.fonte_json or args.questoes_json))
    except RecursionError:
        parser.exit(2, "O JSON tem níveis de aninhamento demais.\n")
    except UnicodeError:
        parser.exit(2, "Erro nos dados: use UTF-8 válido.\n")
    except OSError:
        parser.exit(2, "Erro na execução: não foi possível ler a entrada.\n")
    except (KeyError, TypeError, ValueError) as exc:
        parser.exit(2, f"Erro nos dados ou na execução: {exc}\n")

    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if args.contagem:
        print(json.dumps({"total_fichas": len(result)}))
    elif args.coletanea and not args.indice_json:
        print(result)
    elif args.fonte_json:
        print(json.dumps({campo: result[campo] for campo in ("fonte", "localizador")},
                         ensure_ascii=False, indent=2, allow_nan=False))
    elif args.questoes_json:
        print(json.dumps({"questoes": result.get("questoes", [])},
                         ensure_ascii=False, indent=2, allow_nan=False))
    elif args.markdown:
        print(result['markdown'])
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()


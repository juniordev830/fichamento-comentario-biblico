# Fichamento de comentário bíblico

**Navegação** · [Rodar](#rodar) · [Uso](#uso) · [Fontes e exemplos](#fontes-e-exemplos) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Monte uma ficha de pesquisa com edição, página, paráfrase e sua avaliação.

## Rodar

Python 3.10 ou mais recente. Cada execução lê um JSON local e imprime outro JSON no terminal.

```bash
python app.py exemplo.json
python -m unittest -v
```

## Uso

Preencha a página da edição consultada. O exemplo usa uma obra fictícia para demonstrar o formato. O programa separa a paráfrase da sua avaliação e exporta a ficha no campo `markdown`.

## Fontes e exemplos

Os exemplos incluem referências bíblicas, perguntas e anotações de demonstração. Consulte o texto e o contexto em uma [tradução publicada pela Sociedade Bíblica do Brasil](https://www.sbb.org.br/traducoes-da-biblia). Para aprofundar, o catálogo da [Nova Bíblia de Estudo Almeida](https://www.sbb.org.br/nova-almeida/biblias-de-estudo/biblia-de-estudo-almeida) e o do [Comentário Bíblico Pentecostal do Novo Testamento, CPAD](https://www.cpad.com.br/comentario-biblico-pentecostal-novo-testamento-/p) ajudam a identificar edições. Registre as páginas verificadas na sua própria consulta.

## Exportação para notas

Use `python app.py exemplo.json --markdown > relatorio.md` para exportar a ficha de leitura. O arquivo pode ser aberto diretamente no Obsidian ou em outro editor Markdown. O JSON continua sendo a saída padrão.

Também é possível encadear a ferramenta com outro comando usando `-` como entrada. Exemplo em um terminal Bash:

```bash
cat exemplo.json | python app.py -
```

## Coletânea para o Obsidian

Reúna de 1 a 200 fichas em uma lista JSON, com o mesmo formato de
`exemplo.json` para cada elemento, e exporte tudo em um único documento:

```bash
python app.py fichas.json --coletanea > coletanea.md
```

As fichas aparecem na ordem da lista, com a referência como subtítulo.
Se uma ficha for inválida, a mensagem indica sua posição e a ferramenta
não imprime um documento parcial.

## Código e roteiro de estudo

Como separar o texto atribuído à fonte da avaliação escrita pelo usuário no formato de saída? O [guia de engenharia reversa](docs/ENGENHARIA_REVERSA.md) reúne o mapa dos módulos e uma pergunta técnica baseada no projeto.

Mantido por [João Junior](https://github.com/juniordev830).

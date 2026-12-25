# Fichamento de comentário bíblico

**Navegação** · [Rodar](#rodar) · [Uso](#uso) · [Fontes e exemplos](#fontes-e-exemplos) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Monte uma ficha de pesquisa com edição, página, paráfrase e sua avaliação.

## Conferir a fonte sem compartilhar o fichamento

Na raiz do projeto, use `python app.py exemplo.json --fonte-json` para
obter apenas `fonte` (a citação bibliográfica) e `localizador` (as páginas).
A opção valida a ficha inteira, mas não imprime paráfrase, avaliação,
palavras-chave nem perguntas. Não altera o arquivo.

## Arquitetura e fluxo de dados

```mermaid
flowchart TD
    subgraph inpt["ENTRADA"]
        input("Arquivo ou teclado<br/>JSON")
        cli("Leitura limitada e validação JSON<br/>app.py · ler_entrada / main")
        input -->|"fornece dados"| cli
    end
    subgraph core["FICHAS E COLETÂNEAS"]
        one("Valida ficha<br/>app.py · run")
        many("Valida e filtra coletânea<br/>app.py · coletanea")
        many -->|"valida cada ficha"| one
    end
    subgraph out["SAÍDAS NO TERMINAL"]
        sheet("Ficha completa<br/>JSON ou Markdown")
        ref("Citação e páginas<br/>--fonte-json")
        perguntas("Questões de pesquisa<br/>--questoes-json")
        report("Relatório da coletânea<br/>Markdown, índice ou contagem")
    end
    cli -->|"processa ficha"| one
    cli -->|"processa coletânea"| many
    one -->|"apresenta ficha"| sheet
    one -->|"omite anotações"| ref
    one -->|"seleciona questões"| perguntas
    many -->|"apresenta filtrados"| report
    classDef blue fill:#f0f4ff,stroke:#5975a2,color:#17243b
    classDef green fill:#effbf4,stroke:#537b66,color:#17243b
    classDef peach fill:#fff6eb,stroke:#95664c,color:#17243b
    class input,cli blue
    class one,many green
    class sheet,ref,perguntas,report peach
    style inpt fill:#dce7fa,stroke:#5975a2,color:#17243b,rx:12px,ry:12px
    style core fill:#dceee5,stroke:#537b66,color:#17243b,rx:12px,ry:12px
    style out fill:#f5e6d9,stroke:#95664c,color:#17243b,rx:12px,ry:12px
    linkStyle default stroke:#806b99,stroke-width:1.3px
```

A CLI em [app.py](app.py) lê o JSON localmente, sem modificar a entrada.
Uma ficha gera JSON ou Markdown; com `--fonte-json`, valida a ficha inteira,
mas só imprime a citação e as páginas; com `--questoes-json`, imprime
apenas as questões de pesquisa. A coletânea valida as fichas, aplica
os filtros opcionais e imprime Markdown, um índice JSON ou apenas a contagem.
O [guia do código](docs/ENGENHARIA_REVERSA.md) detalha as funções internas.

## Rodar

Use Python 3.10 ou mais recente, sem dependências externas. Na raiz do clone, execute:

```bash
python app.py exemplo.json
python -m unittest -v
```

O primeiro comando imprime uma ficha fictícia em JSON, com `fonte`,
`localizador` (neste exemplo, `p. 45–46`) e `markdown`. O segundo executa a suíte de testes.

## Uso

Preencha a página da edição consultada. O exemplo usa uma obra fictícia para demonstrar o formato. O programa separa a paráfrase da sua avaliação e exporta a ficha no campo `markdown`.

## Palavras-chave e questões de pesquisa

Acrescente, se desejar, listas de textos ao JSON da ficha:

```json
"palavras_chave": ["oração", "perseverança"],
"questoes": ["Qual é o papel do contexto nesta passagem?"]
```

A ferramenta remove espaços das pontas de cada item, ignora duplicatas
exatas e preserva a ordem. Listas vazias não geram seções; uma lista com
itens vazios ou que não sejam texto é rejeitada. Se os campos forem
omitidos, a estrutura do JSON e do Markdown produzidos não muda.

## Fontes e exemplos

Os exemplos incluem referências bíblicas, perguntas e anotações de demonstração. Consulte o texto e o contexto em uma [tradução publicada pela Sociedade Bíblica do Brasil](https://www.sbb.org.br/traducoes-da-biblia). Para aprofundar, o catálogo da [Nova Bíblia de Estudo Almeida](https://www.sbb.org.br/nova-almeida/biblias-de-estudo/biblia-de-estudo-almeida) e o do [Comentário Bíblico Pentecostal do Novo Testamento, CPAD](https://www.cpad.com.br/comentario-biblico-pentecostal-novo-testamento-/p) ajudam a identificar edições. Registre as páginas verificadas na sua própria consulta.

## Exportação para notas

Use `python app.py exemplo.json --markdown > relatorio.md` para exportar a ficha de leitura. O arquivo pode ser aberto diretamente no Obsidian ou em outro editor Markdown. O JSON continua sendo a saída padrão.

Paráfrase e avaliação preservam a formatação Markdown autoral, inclusive a
indentação da primeira linha em blocos de código. Se usar
um bloco cercado por crases ou tis, feche-o no mesmo campo para não
englobar a seção seguinte. Uma cerca aberta interrompe a exportação
sem escrever uma ficha parcial. Veja os
[critérios](docs/specs/cercas-markdown-nos-campos.md).

Também é possível encadear a ferramenta com outro comando usando `-` como entrada. Exemplo em um terminal Bash:

```bash
cat exemplo.json | python app.py -
```

## Coletânea para o Obsidian

Reúna de 1 a 200 fichas em uma lista JSON, com o mesmo formato de
`exemplo.json` para cada elemento. O arquivo `fichas.json` dos comandos
abaixo é uma entrada criada por você e não acompanha o clone. Para testar
a coletânea agora, sem criar ou sobrescrever arquivos, use este exemplo
em Bash:

```bash
python -c 'import json; from pathlib import Path; print(json.dumps([json.loads(Path("exemplo.json").read_text(encoding="utf-8"))]))' | python app.py - --coletanea
```

O terminal mostra a coletânea Markdown com uma ficha de João 15:1–8.
Quando tiver seu próprio `fichas.json`, exporte-o assim:

```bash
python app.py fichas.json --coletanea > coletanea.md
```

As fichas aparecem na ordem da lista, com a referência como subtítulo.
Se várias fichas incluídas tiverem a mesma referência exibida, os subtítulos
mostram `(ficha 1 de N)`, `(ficha 2 de N)` e assim por diante, para distinguir
as notas na navegação do Obsidian. A numeração considera apenas as fichas
selecionadas. Veja os [critérios](docs/specs/referencias-repetidas-coletanea.md).
Se uma ficha for inválida, a mensagem indica sua posição e a ferramenta
não imprime um documento parcial.

Para exportar só as fichas de um tema, use:

```bash
python app.py fichas.json --coletanea --palavra-chave "oração" > oracao.md
```

O filtro compara a palavra-chave inteira, sem distinguir caixa, acentos ou
variações de espaço. Um filtro textual formado apenas por acentos soltos é
recusado em vez de gerar uma coletânea vazia. Fichas sem a palavra-chave não aparecem; a lista ainda
é validada por inteiro antes da exportação.

Para reunir fichas da mesma passagem sem editar a coletânea, use:

```bash
python app.py fichas.json --coletanea --referencia "João 15:1–8"
```

A referência precisa corresponder por inteiro: o filtro ignora caixa,
acentos e variações de espaço, mas não interpreta intervalos, abreviações
nem pontuação. Combine com `--palavra-chave` para exigir os dois critérios.
Todas as fichas continuam sendo validadas, mesmo as que não forem exibidas.

Para reunir fichas de um autor, use:

```bash
python app.py fichas.json --coletanea --autor "Ana Exemplo"
```

O nome completo deve corresponder ao campo `autor`, sem distinguir caixa,
acentos ou variações de espaço. O filtro pode ser combinado com
`--referencia` e `--palavra-chave`, e não altera o arquivo de origem.

Se um autor tiver várias obras na coletânea, selecione só uma delas:

```bash
python app.py fichas.json --coletanea --autor "Ana Exemplo" --obra "Lições da Fé"
```

O filtro `--obra` compara o título inteiro do campo `obra`, sem distinguir
caixa, acentos ou variações de espaço. O filtro aceita também
`--referencia` e `--palavra-chave`. As fichas preservam a ordem da lista e
todas são validadas antes da exportação, mesmo as que não correspondem.

Para distinguir edições da mesma obra, use, por exemplo,
`python app.py fichas.json --coletanea --edicao "2ª edição" --indice-json`.
O texto inteiro da edição deve corresponder, ignorando caixa, acentos e
variações de espaço. A opção combina com os demais filtros, preserva a
ordem das fichas e não altera a entrada.

### Índice bibliográfico em JSON

Para consultar as fontes sem exportar as anotações, use:

```bash
python app.py fichas.json --coletanea --indice-json --autor "Ana Exemplo" > indice.json
python app.py fichas.json --coletanea --indice-json --autor "Ana Exemplo" --ano 2026 > indice-2026.json
```

Use `--ano ANO` para consultar o ano exato da edição, tanto no Markdown da
coletânea quanto no índice, sozinho ou junto de outros filtros.

Cada item contém apenas `referencia`, `autor`, `obra`, `edicao`, `ano`,
`pagina_inicial` e `pagina_final`. Em citações de uma página, os
dois números são iguais. O índice combina com todos os filtros da
coletânea, mantém a ordem e as repetições e retorna `[]` se não houver
correspondências. Todas as fichas são validadas antes da saída; paráfrases,
avaliações, palavras-chave e questões não são exportadas.

Para selecionar edições de um período, use `--coletanea --ano-entre 2020 2026`.
Os limites são inclusivos e o filtro pode ser combinado com autor, obra,
referência, palavra-chave ou `--indice-json`, mas não com `--ano`.
Para conferir só o número de fichas selecionadas, use
`python app.py fichas.json --coletanea --contagem --ano 2026`.
O JSON contém apenas `total_fichas`, sem nomes, referências ou anotações.
Os filtros e a validação de todas as fichas continuam iguais; duplicatas
continuam contando separadamente. Não combine com `--indice-json`.

A ordem original da coletânea é preservada.

## Código e roteiro de estudo

Como separar o texto atribuído à fonte da avaliação escrita pelo usuário no formato de saída? O [guia de engenharia reversa](docs/ENGENHARIA_REVERSA.md) reúne o mapa dos módulos e uma pergunta técnica baseada no projeto.

Mantido por [João Junior](https://github.com/juniordev830).

## Distribuição v1.1.0 e privacidade

O escopo desta versão é a CLI local Linux de fichamento de comentários e
coletâneas, com saída JSON/Markdown e sem serviços externos. A licença
[MIT](LICENSE) acompanha o pacote de código-fonte. Consulte o
[guia de distribuição](docs/DISTRIBUICAO.md) para direitos, limites,
construção reproduzível, atualização e reversão. A ferramenta não
fornece conteúdo de comentários; use suas próprias anotações autorizadas.

A entrada de até 1.000.000 bytes é somente leitura. Arquivos especiais
e links simbólicos finais são recusados. Use `--contagem` para totais sem
dados pessoais; `--fonte-json` e `--indice-json` ainda revelam metadados
bibliográficos. `--questoes-json` ainda revela o texto das perguntas.
Não use a entrada original como destino do redirecionamento de saída. Em erro de dados a CLI não imprime relatórios
parciais; o shell pode truncar arquivos redirecionados antes da execução.

## Exportar perguntas de uma ficha

Use `python app.py exemplo.json --questoes-json` para obter apenas o campo
`questoes`. Uma ficha sem perguntas retorna `{"questoes": []}`. A opção é
exclusiva para uma ficha, valida todos os seus campos e não inclui a
paráfrase, a avaliação nem os metadados bibliográficos. A entrada permanece
inalterada. O texto das perguntas é exibido: confira se ele contém dados
privados antes de compartilhar a saída.

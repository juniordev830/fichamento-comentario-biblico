# Engenharia reversa e estudo — Fichamento de comentário bíblico

## Objetivo e fluxo

Registro de fonte, edição, páginas, paráfrase e avaliação. app.py valida os campos e formata Markdown para preservar juntos os dados bibliográficos e as observações do leitor.

**Tecnologias identificadas** · Python.

**Revisão de referência** · `af9f451a0764`.

A CLI valida a ficha completa antes de renderizar ou selecionar campos.
As saídas `--fonte-json` e `--questoes-json` omitem paráfrase e avaliação
e não constroem o Markdown. A coletânea valida todas as fichas, mesmo as
que não passam pelos filtros.

## Mapa do código

| Caminho | Papel de leitura | Símbolos selecionados |
| --- | --- | --- |
| [app.py](../app.py) | Ponto de leitura para entrada ou composição | `texto`, `inteiro`, `texto_markdown`, `run`, `objeto_sem_campos_repetidos`, `rejeitar_constante_json`, `main` |
| [tools/package.py](../tools/package.py) | Constrói o ZIP reproduzível com lista explícita de arquivos | `construir`, `main` |

## Roteiro de estudo e desenvolvimento

1. Comece pelo fluxo descrito acima e localize seus pontos de entrada no mapa. Acompanhe uma entrada válida até a transformação ou a resposta.
2. Abra um teste relacionado ao fluxo e descreva qual regra ele protege. Compare o tratamento esperado para entradas válidas, inválidas e nos limites.
3. Ao adicionar uma regra, determine qual módulo controla o dado e cubra o caso nesse nível. Em seguida, confira o efeito no comando, na API ou na interface de entrada.

**Pergunta de entrevista**

Como separar o texto atribuído à fonte da avaliação escrita pelo usuário no formato de saída?

## Testes versionados

Arquivos para começar a leitura dos cenários de teste: [test_app.py](../test_app.py), [test_json_size_limit.py](../test_json_size_limit.py), [test_saida_markdown.py](../test_saida_markdown.py), [test_stdin.py](../test_stdin.py), [test_validation.py](../test_validation.py).

Os comandos e versões de runtime usados no CI ficam em [.github/workflows/testes.yml](../.github/workflows/testes.yml).

[Voltar ao README](../README.md).

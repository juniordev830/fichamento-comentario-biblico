# Distribuição local v1.1.0

Escopo: CLI Python 3.10+ para fichamento individual, coletâneas (1–200
fichas), filtros e exportações JSON/Markdown. Sem servidor, conta,
sincronização, telemetria, OCR ou leitor de comentários bíblicos. Plataforma
de referência: Linux; Python 3.10 e 3.12 no CI. Só usa biblioteca padrão.
O pacote de código-fonte não inclui o interpretador Python.

A versão 1.1.0 acrescenta a exportação isolada de questões
(`--questoes-json`) à versão 1.0.0, mantendo as entradas e saídas anteriores.
A lista explícita do ZIP contém todos os testes `test_*.py` da raiz; um
teste de inventário verifica sua presença e conteúdo.

## Direitos

O histórico do projeto registra a licença [MIT](../LICENSE), copyright
João Junior (2026). Preserve o texto da licença em toda redistribuição.
O exemplo contém autora, obra e anotações fictícias; as referências
bíblicas e links para editoras não são reproduções de obras de terceiros.
Não há corpus externo nem dependências distribuídas no pacote. A licença
não concede direitos sobre textos que o usuário importe; não distribua
comentários, traduções ou anotações de terceiros sem permissão.

## Construção e verificação

Na raiz, em um checkout limpo da revisão validada:

`python -m unittest discover -v`

`python tools/package.py /tmp/fichamento-comentario-biblico-1.1.0.zip`

O script usa lista explícita de arquivos, horários e permissões fixos,
sem compressão, de modo que duas construções a partir do mesmo conteúdo
sejam byte a byte iguais. Não inclui dados locais, históricos Git ou
ambientes virtuais, e não sobrescreve um destino existente.

Extraia o ZIP em uma pasta nova, entre em
`fichamento-comentario-biblico-1.1.0` e rode os testes novamente e
`python app.py exemplo.json --fonte-json` e
`python app.py exemplo.json --questoes-json`. Compare o SHA-256 antes de
distribuir. O CI repete a reconstrução e testa o conteúdo extraído.

## Dados e reversão

A leitura não altera o arquivo de entrada; não há banco nem migrações.
Use arquivo regular ou stdin. Limite: 1.000.000 bytes UTF-8 e 200 fichas.
Links simbólicos finais, FIFOs, controles C0/C1 (exceto tabulação e
quebras de linha) e chaves JSON repetidas são recusados. O mecanismo
antirrace de abertura é mais forte em POSIX; mantenha os documentos em
diretórios confiáveis, sem edições simultâneas durante a leitura.

O retorno é 0 em sucesso e 2 em dados/argumentos inválidos. A saída
completa e Markdown incluem anotações; arquivos Markdown são conteúdo
autoral, não HTML sanitizado. Consulte apenas entradas confiáveis.
A contagem não revela nomes, páginas ou notas. Índice e fonte JSON
exibem metadados bibliográficos, não anotações. Questões JSON exibem
apenas as perguntas, que também podem conter dados privados. Erros de
leitura e chaves duplicadas não imprimem caminhos nem chaves; argumentos digitados no
terminal podem ficar no histórico do shell. Redirecionamento `>` é
controlado pelo shell e pode truncar um arquivo mesmo se a CLI falhar.
Use destino novo e confira o código de retorno antes de publicar.
Para voltar a uma versão, extraia o pacote anterior validado e execute
nele, mantendo o JSON original e os relatórios anteriores.

## Benchmark

`python tools/benchmark.py` executa a contagem em cinco processos por
tamanho, com 1, 50 e 200 fichas fictícias, mediana incluindo inicialização
do Python. O CI executa a mesma medição; não há promessa de SLA.

Referência medida em Linux, Python 3.12.16, 24/12/2026: medianas
26,92 ms (1 ficha), 26,91 ms (50), 36,44 ms (200). Inclui a criação do
processo e o processamento do JSON por stdin; máquinas diferentes
terão resultados diferentes.

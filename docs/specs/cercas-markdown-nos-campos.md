# Delimitar blocos de código dos campos Markdown

- Paráfrase e avaliação podem conter Markdown autoral. Linhas de cerca com até três espaços de recuo e três ou mais crases ou tis precisam fechar no mesmo campo, com o mesmo sinal, comprimento igual ou maior e sem texto após o fechamento.
- Um campo com cerca aberta não pode absorver a seção ou a ficha seguinte. O comando informa o campo (e a posição na coletânea), retorna 2 e não imprime saída parcial, inclusive no JSON que contém o Markdown.
- Cercas válidas, marcações na mesma linha do texto e trechos indentados com quatro espaços não são reescritos. Esta é uma checagem delimitada de cercas, não um validador Markdown completo.

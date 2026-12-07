# Distinguir fichas com a mesma referência na coletânea

Quem compara várias obras sobre uma passagem precisa distinguir as fichas na
lista de títulos do documento mesmo quando a referência é a mesma.

## Aceitação

- Se duas ou mais fichas incluídas tiverem o mesmo título de referência
  exportado, acrescentar `(ficha 1 de N)`, `(ficha 2 de N)` etc. aos títulos
  dessas fichas, na ordem da lista.
- O total inclui só fichas selecionadas pelo filtro, se usado. Se a seleção
  contiver apenas uma ocorrência, o título continua sem sufixo.
- A lista ainda é validada por inteiro antes de produzir saída; as fichas e
  o arquivo original não são alterados. O Markdown de uma ficha individual
  e sua saída JSON mantêm o contrato.

Verificação: `python -m unittest -v test_coletanea`.

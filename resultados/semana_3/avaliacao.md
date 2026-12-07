# Resultados da Semana 3

## Validação e seleção

Cinco dobras estratificadas e agrupadas, com as mesmas divisões da Semana 2.
A seleção usa a média de Average Precision (AP) por dobra. O desvio padrão descreve a variação entre dobras.
Entre os modelos treinados, a regressão tem preferência se ficar até 0,005 AP abaixo do melhor.

| Modelo | Configuração | AP média | Desvio padrão | Tempo (s) |
|---|---|---:|---:|---:|
| Dummy | classe mais frequente | 0.1553 | 0.0057 | 0.01 |
| Regressão logística | C=1.0 | 0.2904 | 0.0113 | 0.12 |
| Regressão logística | C=0.1 | 0.2908 | 0.0111 | 0.12 |
| Regressão logística | C=10.0 | 0.2903 | 0.0113 | 0.12 |
| Floresta aleatória | 100 árvores, profundidade=8, folha mínima=5 | 0.3558 | 0.0147 | 1.66 |
| Floresta aleatória | 100 árvores, profundidade=8, folha mínima=20 | 0.3479 | 0.0125 | 1.59 |
| Floresta aleatória | 100 árvores, profundidade=None, folha mínima=5 | 0.3442 | 0.0187 | 2.32 |
| Floresta aleatória | 100 árvores, profundidade=None, folha mínima=20 | 0.3506 | 0.0131 | 1.87 |

**Modelo selecionado.** Floresta aleatória (100 árvores, profundidade=8, folha mínima=5).
**Limiar selecionado.** 0.20948298, pelo maior F1 nas pontuações fora da dobra.

| Limiar | Precisão | Revocação | F1 | VN | FP | FN | VP |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0,50 | 0.5758 | 0.0249 | 0.0476 | 8294 | 28 | 1491 | 38 |
| Selecionado | 0.3265 | 0.5180 | 0.4005 | 6688 | 1634 | 737 | 792 |

## Teste reservado

O pipeline foi reajustado nas 9851 sessões de desenvolvimento com a configuração selecionada.
O teste contém 2479 sessões. A AP do modelo nesse conjunto foi **0.3545**.

| Precisão | Revocação | F1 | VN | FP | FN | VP |
|---:|---:|---:|---:|---:|---:|---:|
| 0.3287 | 0.4960 | 0.3954 | 1716 | 384 | 191 | 188 |

![Matriz de confusão do teste](matriz_confusao.png)

## Análise de erros

As linhas abaixo identificam casos pelo índice de origem no CSV, começando em zero.
Foram escolhidos o falso positivo com maior pontuação e o falso negativo com menor pontuação, quando presentes.

| Caso | Índice | Tipo de visitante | Páginas de produto | Duração em páginas de produto | Pontuação |
|---|---:|---|---:|---:|---:|
| Falso positivo | 11056 | Returning_Visitor | 315 | 11232.7 | 0.5652 |
| Falso negativo | 7367 | Returning_Visitor | 1 | 27.2 | 0.0202 |

O primeiro caso mostra que um padrão de navegação associado a compras pode ocorrer mesmo quando a sessão termina sem conversão.
O segundo mostra que uma compra pode ocorrer com sinais que o modelo pontua como fracos. Os registros não revelam a causa desses erros.

| Tipo de visitante | Sessões | Compras | Precisão | Revocação | F1 | VN | FP | FN | VP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| New_Visitor | 321 | 85 | 0.3626 | 0.7294 | 0.4844 | 127 | 109 | 23 | 62 |
| Other | 13 | 2 | — | — | — | — | — | — | — |
| Returning_Visitor | 2145 | 292 | 0.3163 | 0.4247 | 0.3626 | 1585 | 268 | 168 | 124 |

As métricas por grupo exigem pelo menos 20 sessões de cada classe. A comparação é descritiva e depende do volume e da taxa de compra de cada grupo.

## Ética e limites

- O alvo registra compra observada. O dataset não informa a intenção declarada nem o motivo de uma desistência.
- As entradas são resumos históricos. Seria necessário validar com eventos temporais para estimar conversão durante a navegação.
- As pontuações não foram calibradas. O limiar maximiza F1 nesta validação e pode ter outro efeito em uma loja com perfil diferente.
- O protótipo usa dados públicos e entradas agregadas. Em aplicação real, minimize a coleta de navegação e valide o desempenho em outros períodos e públicos antes de usar as pontuações em decisões sobre clientes.

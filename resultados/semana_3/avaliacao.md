# Resultados da Semana 3

## Validação e seleção

Cinco dobras estratificadas e agrupadas, com as mesmas divisões da Semana 2.
A seleção usa a média de Average Precision (AP) por dobra. O desvio padrão descreve a variação entre dobras.
Entre os modelos treinados, a regressão tem preferência se ficar até 0,005 AP abaixo do melhor.

| Modelo | Configuração | AP média | Desvio padrão | Tempo (s) |
|---|---|---:|---:|---:|
| Dummy | classe mais frequente | 0.1553 | 0.0057 | 0.02 |
| Regressão logística | C=1.0 | 0.2904 | 0.0113 | 0.29 |
| Regressão logística | C=0.1 | 0.2908 | 0.0111 | 0.33 |
| Regressão logística | C=10.0 | 0.2903 | 0.0113 | 0.33 |
| Floresta aleatória | 100 árvores, profundidade=8, folha mínima=5 | 0.3553 | 0.0145 | 2.34 |
| Floresta aleatória | 100 árvores, profundidade=8, folha mínima=20 | 0.3480 | 0.0131 | 2.10 |
| Floresta aleatória | 100 árvores, profundidade=None, folha mínima=5 | 0.3458 | 0.0174 | 3.09 |
| Floresta aleatória | 100 árvores, profundidade=None, folha mínima=20 | 0.3503 | 0.0133 | 2.48 |

**Modelo selecionado.** Floresta aleatória (100 árvores, profundidade=8, folha mínima=5).
**Limiar selecionado.** 0.20881667, pelo maior F1 nas pontuações fora da dobra.

| Limiar | Precisão | Revocação | F1 | VN | FP | FN | VP |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0,50 | 0.5821 | 0.0255 | 0.0489 | 8294 | 28 | 1490 | 39 |
| Selecionado | 0.3238 | 0.5199 | 0.3991 | 6662 | 1660 | 734 | 795 |

## Teste reservado

O pipeline foi reajustado nas 9851 sessões de desenvolvimento com a configuração selecionada.
O teste contém 2479 sessões. A AP do modelo nesse conjunto foi **0.3579**.

| Precisão | Revocação | F1 | VN | FP | FN | VP |
|---:|---:|---:|---:|---:|---:|---:|
| 0.3276 | 0.4987 | 0.3954 | 1712 | 388 | 190 | 189 |

![Matriz de confusão do teste](matriz_confusao.png)

## Análise de erros

As linhas abaixo identificam casos pelo índice de origem no CSV, começando em zero.
Foram escolhidos o falso positivo com maior pontuação e o falso negativo com menor pontuação, quando presentes.

| Caso | Índice | Tipo de visitante | Páginas de produto | Duração em páginas de produto | Pontuação |
|---|---:|---|---:|---:|---:|
| Falso positivo | 11056 | Returning_Visitor | 315 | 11232.7 | 0.5689 |
| Falso negativo | 7367 | Returning_Visitor | 1 | 27.2 | 0.0202 |

O primeiro caso mostra que um padrão de navegação associado a compras pode ocorrer mesmo quando a sessão termina sem conversão.
O segundo mostra que uma compra pode ocorrer com sinais que o modelo pontua como fracos. Os registros não revelam a causa desses erros.

| Tipo de visitante | Sessões | Compras | Precisão | Revocação | F1 | VN | FP | FN | VP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| New_Visitor | 321 | 85 | 0.3647 | 0.7294 | 0.4863 | 128 | 108 | 23 | 62 |
| Other | 13 | 2 | — | — | — | — | — | — | — |
| Returning_Visitor | 2145 | 292 | 0.3141 | 0.4281 | 0.3623 | 1580 | 273 | 167 | 125 |

As métricas por grupo exigem pelo menos 20 sessões de cada classe. A comparação é descritiva e depende do volume e da taxa de compra de cada grupo.

## Ética e limites

- O alvo registra compra observada. O dataset não informa a intenção declarada nem o motivo de uma desistência.
- As entradas são resumos históricos. Seria necessário validar com eventos temporais para estimar conversão durante a navegação.
- As pontuações não foram calibradas. O limiar maximiza F1 nesta validação e pode ter outro efeito em uma loja com perfil diferente.
- O protótipo usa dados públicos e entradas agregadas. Em aplicação real, minimize a coleta de navegação e valide o desempenho em outros períodos e públicos antes de usar as pontuações em decisões sobre clientes.

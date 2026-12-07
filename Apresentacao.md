# Roteiro da defesa — 13 minutos

**Antes de começar.** Abra a apresentação **Defesa — Estimativa de intenção de compra** no Spaces e o Streamlit na página **Sessões históricas**. Para preparar os arquivos e iniciar o aplicativo, siga o [passo a passo do README](README.md#como-abrir-a-demonstração). Os números abaixo usam a execução de referência. Confira as métricas do seu ambiente no ensaio. Deixe a matriz de confusão e o gráfico de limiares abertos como apoio.

| Tempo | Slide | Ação |
|---|---|---|
| 0:00–0:30 | 1. Capa | Apresente o grupo e o tema. |
| 0:30–2:00 | 2. Problema | Explique a pergunta e a unidade de análise. |
| 2:00–3:10 | 3. Dados | Mostre o desbalanceamento e as entradas. |
| 3:10–3:55 | 4. Método | Explique o teste reservado e a escolha do limiar. |
| 3:55–4:25 | 5. Comparação | Mostre a AP média de cada modelo. |
| 4:25–5:00 | 6. Variáveis | Compare os três conjuntos de entradas da floresta. |
| 5:00–6:30 | 7. Demonstração | Passe ao navegador e compare um acerto com um falso negativo. |
| 6:30–8:30 | 8. Capacidade | Em Análise da validação, altere de 50 para 100 sessões. |
| 8:30–10:00 | 9. Visitantes | Compare os resultados por grupo e mostre um exemplo de erro. |
| 10:00–11:40 | 10. Resultados | Volte aos slides e interprete a matriz de confusão do teste. |
| 11:40–12:50 | 11. Limites | Explique o próximo experimento. |
| 12:50–13:00 | 13. Encerramento | Vá direto ao último slide, agradeça e abra para perguntas. |
| Perguntas | 12. Limiar | Volte a este slide de apoio se a banca perguntar sobre precisão e revocação. |

## 0:00–2:00 · Problema

**Na tela:** Estimativa de intenção de compra em loja virtual.

**Fala sugerida**

> Imagine duas pessoas em uma loja virtual. Uma consulta uma página de produto e sai. A outra passa vários minutos comparando itens. Essas visitas deixam sinais diferentes. Nossa pergunta foi quanto esses sinais ajudam a identificar sessões que terminam em compra.
>
> O projeto usa uma sessão como unidade de análise. O desfecho vem de `Revenue`, que indica se houve compra durante a sessão. Construímos um modelo que pontua cada sessão e um protótipo que permite comparar essa pontuação com o desfecho observado.

**Transição.** “Para saber se esses sinais ajudam, precisamos medir o desempenho em sessões que o modelo nunca viu.”

## 2:00–5:00 · Dados e abordagem

**Na tela:** 12.330 sessões, 1.908 compras e cinco dobras de validação.

**Fala sugerida**

> Usamos uma base pública do UCI com 12.330 sessões. Aproximadamente 15,5% terminaram em compra. Se o modelo previsse sempre “sem compra”, acertaria cerca de 84,5% das sessões, mas deixaria todas as compras passar. Por isso usamos Average Precision, que resume a relação entre precisão e revocação ao variar o limiar.
>
> As entradas incluem contagem e duração de visitas a páginas administrativas, informativas e de produto, além de mês, fim de semana e tipo de visitante. Excluímos `PageValues` porque seu cálculo está associado a transações e precisaria ser verificado antes de ser usado em uma previsão.
>
> Reservamos 2.479 sessões para o teste final. Nas 9.851 restantes, comparamos os modelos nas mesmas cinco dobras e mantivemos sessões com entradas idênticas na mesma partição. A referência obteve AP média de 0,1553, a melhor regressão logística obteve 0,2908 e a floresta aleatória chegou a 0,3558. Escolhemos a floresta e definimos o limiar de 0,2095 pelo maior F1 na validação. Só depois aplicamos as duas escolhas ao teste.
>
> Mantendo a configuração da floresta e as cinco dobras, testamos grupos de entradas. Só com contagens, a AP média foi 0,2472. Com durações, subiu para 0,2632. Com mês, fim de semana e tipo de visitante, chegou a 0,3558. O resultado mede o ganho do conjunto de contexto. Cada variável precisaria de um experimento próprio para estimar sua contribuição.

**Transição.** “Vou mostrar como essa decisão aparece no protótipo.”

## 5:00–10:00 · Demonstração

| Tempo | Ação na tela | Fala sugerida |
|---|---|---|
| 5:00–5:45 | Em **Sessões históricas**, selecione **Compra identificada** e aponte o cartão. | “A pontuação ficou acima do limiar. A classe prevista e o desfecho observado foram compra.” |
| 5:45–6:30 | Selecione **Compra que o modelo deixou passar** e abra **Dados da sessão**. | “A pontuação foi 0,0202, abaixo do limiar, e houve compra. É um falso negativo.” |
| 6:30–8:30 | Abra **Análise da validação → Capacidade**. Ajuste **Sessões a revisar** de 50 para 100. | “Cada sessão foi pontuada por um modelo que não a viu no treino da dobra. Nas 100 primeiras posições, há 60 compras. Ao selecionar 100 sessões ao acaso, esperaríamos 15,5 em média. A priorização ainda gera 40 alertas incorretos e deixa 1.469 compras fora da seleção.” |
| 8:30–10:00 | Abra **Tipos de visitante** e escolha **Novo** ou **Recorrente** para examinar os erros. | “No limiar escolhido, a revocação foi de 81,9% entre novos e 43,1% entre recorrentes na validação. Olhem o tamanho e o número de compras em cada grupo. A diferença é descritiva e pode mudar com outro público.” |

**Transição.** “O simulador e o diagnóstico usam o conjunto de desenvolvimento. Agora vou mostrar a avaliação nas 2.479 sessões reservadas para teste.”

## 10:00–13:00 · Resultados e limites

**Na tela:** 188 compras identificadas de 379, 384 alertas incorretos e AP de 0,3545 no teste.

**Fala sugerida**

> No teste reservado, a Average Precision foi 0,3545 e o F1 foi 0,3954. O modelo sinalizou 572 sessões. Destas, 188 terminaram em compra, o que dá precisão de 32,9%. Como havia 379 compras no total, ele encontrou 49,6% delas. A matriz também mostra 191 compras que passaram sem alerta e 384 alertas em sessões sem compra.
>
> Os sinais de navegação ajudaram a distinguir as sessões, mas os erros limitam o uso dessas pontuações em decisões sobre clientes. O alvo registra compra observada, e os dados são resumos históricos. Para avaliar o modelo durante a navegação, precisaríamos de eventos com horário e de um momento definido para a previsão. Também precisaríamos validar o desempenho em outros períodos, públicos ou lojas.
>
> O protótipo deixa visível o efeito do limiar e permite examinar casos individuais. O README documenta como reproduzir o treinamento, a avaliação e a demonstração.

## Perguntas que podem surgir

**Fala de encerramento no slide 13.** “Obrigado pela atenção. Agora podemos responder às perguntas da banca.”

- **Por que a floresta foi escolhida?** Obteve a maior AP média usando as mesmas entradas e as mesmas dobras. O teste final só foi usado depois da escolha do modelo e do limiar.
- **Selecionar 100 sessões é o mesmo que aplicar o limiar 0,2095?** A capacidade limita a quantidade revisada e seleciona as 100 maiores pontuações. O limiar sinaliza todas as sessões acima de uma pontuação fixa. O slide 12 mostra o efeito de mudar esse limiar na validação.
- **A priorização geraria 60 novas vendas?** As 60 compras já ocorreram nas sessões históricas priorizadas. Medir vendas adicionais exigiria avaliar uma intervenção na loja.
- **Uma pontuação de 0,30 significa 30% de chance de compra?** A pontuação de 0,30 fica acima do limiar adotado. Seu valor como probabilidade exigiria uma avaliação de calibração.
- **Qual seria o próximo experimento?** Definir quando a previsão será feita durante a sessão e testar o modelo usando apenas eventos já disponíveis naquele momento.

## Material para apresentação sem execução ao vivo

Se o Streamlit falhar, use o slide 7 e o [falso negativo no relatório](resultados/semana_3/avaliacao.md#análise-de-erros) para comparar previsão e desfecho. Mostre o cenário de 100 revisões no slide 8 e os resultados por visitante no slide 9. Aos 10 minutos, siga para o teste reservado no slide 10.

- [Matriz de confusão no teste](resultados/semana_3/matriz_confusao.png)
- [Efeito do limiar na validação](resultados/semana_3/efeito_limiar.png)
- [Casos históricos e métricas por grupo](resultados/semana_3/avaliacao.md#análise-de-erros)

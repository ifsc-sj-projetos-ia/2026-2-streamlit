# Estimativa de intenção de compra em loja virtual

## Problema e escopo

O projeto investiga se contagens e durações de visitas a páginas, mês, fim de semana e tipo de visitante ajudam a identificar sessões que terminam em compra. O protótipo recebe os dados resumidos de uma sessão, calcula uma pontuação e aplica o limiar escolhido na validação. O desfecho real aparece quando a sessão vem da base histórica.

## Requisitos implementados

- Carregar e validar as colunas de entrada e o alvo `Revenue`.
- Comparar um classificador de referência, regressão logística e floresta aleatória por validação cruzada.
- Salvar o pipeline e gerar métricas, matriz de confusão e análise de erros.
- Avaliar exemplos históricos e entradas de formulário em Streamlit. Informar os campos que contêm valores inválidos.
- Reproduzir o experimento em CPU seguindo as instruções do README.

## Dados e método

A [base do UCI](https://archive.ics.uci.edu/dataset/468/online%2Bshoppers%2Bpurchasing%2Bintention%2Bdataset), de Sakar e Kastro, contém 12.330 sessões, incluindo 1.908 compras. A divisão reservou 2.479 sessões para teste e usou 9.851 para desenvolvimento. Sessões com entradas idênticas permaneceram juntas na divisão e nas cinco dobras. `PageValues` foi excluída porque seu cálculo está associado a transações.

A floresta aleatória com 100 árvores, profundidade máxima 8 e mínimo de cinco amostras por folha obteve 0,3553 de Average Precision média na validação. A melhor regressão logística obteve 0,2908 e a referência obteve 0,1553. O maior F1 nas previsões fora da dobra definiu o limiar de 0,2088. O modelo selecionado foi reajustado no desenvolvimento e avaliado no teste reservado.

## Resultados no teste

| Average Precision | Precisão | Revocação | F1 |
|---:|---:|---:|---:|
| 0,3579 | 32,8% | 49,9% | 0,3954 |

O modelo identificou 189 compras, deixou passar 190 e gerou 388 alertas em sessões sem compra. A revocação foi de 72,9% para visitantes novos e 42,8% para recorrentes. A diferença descreve este teste e merece validação com outros dados. A [avaliação completa](resultados/semana_3/avaliacao.md) inclui a matriz e exemplos de erros.

## Ética e limitações

O alvo indica uma compra observada. O projeto não mede a intenção declarada nem explica por que uma pessoa desistiu. As pontuações não foram calibradas e os resumos históricos não permitem avaliar o desempenho nos primeiros minutos de navegação. A interface usa dados agregados e roda localmente sem coletar identificadores. Uma aplicação comercial exigiria validar o desempenho em outros períodos e públicos e limitar a coleta de dados de navegação.

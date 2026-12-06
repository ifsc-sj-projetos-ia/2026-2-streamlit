# Cronograma de implementação do projeto de estimativa de intenção de compra

O cronograma cobre quatro semanas de trabalho, divididas em 20 dias úteis relativos. O Dia 1 corresponde ao início do projeto. Ao longo do mês, o grupo entregará um experimento reproduzível em Python e um protótipo local que estima se uma sessão histórica de navegação termina em compra.

[Proposta completa do projeto](Proposta_Estimativa_Intencao_de_Compra.md) · [Enunciado ICD/ADS](Especificacao_Projeto_ICD_ADS.docx)

## Semana 1 — Escopo e dados

| Dia | Atividades | Evidência de conclusão |
|---|---|---|
| 1 | Fixar a pergunta de pesquisa, definir a sessão como unidade de análise e `Revenue` como alvo. Conferir acesso à organização do IFSC no GitHub e preparar o ambiente Python e a estrutura inicial do projeto. | Escopo registrado e ambiente executando um script simples. |
| 2 | Baixar o CSV do UCI. Registrar fonte, licença CC BY 4.0 e instruções de obtenção. Criar `notebooks/01_exploracao.ipynb` e carregar o arquivo com pandas. | Notebook executável que exibe dimensões, colunas e amostra da base. |
| 3 | Conferir o esquema e preparar a divisão estratificada de 80% para desenvolvimento e 20% para teste, com semente 42. Verificar possíveis duplicatas antes da divisão. Se forem registros distintos com entradas idênticas, mantê-los na mesma partição quando houver risco de contaminar a avaliação. Reservar o teste final. | Divisão reproduzível, sem sobreposição de registros, com a proporção das classes registrada. |
| 4 | Explorar a partição de desenvolvimento. Verificar tipos, categorias, valores ausentes, intervalos, contagens de compra e distribuições de páginas e durações. | Notebook com gráficos e observações sobre qualidade e desbalanceamento. |
| 5 | Definir as variáveis de entrada iniciais e registrar a exclusão de `PageValues` devido ao risco de vazamento. Criar um dicionário de dados e registrar que o recorte usa resumos históricos de sessão. | Lista de entradas, regra de seleção e primeira versão da seção de dados do README. |

**Marco da semana.** O grupo consegue explicar o que constitui uma sessão, o que o alvo mede e quais dados entram no modelo. A partição de teste está reservada.

## Semana 2 — Preparação e modelos de referência

| Dia | Atividades | Evidência de conclusão |
|---|---|---|
| 6 | Implementar a leitura do CSV, a seleção de colunas e a validação de entradas. Extrair a lógica reutilizável do notebook para um módulo Python. | Um script reproduz o carregamento e a divisão definida na semana anterior. |
| 7 | Montar um pipeline com codificação das variáveis categóricas e escala das numéricas para a regressão logística. Configurar o tratamento de categorias desconhecidas e ajustar as transformações dentro de cada divisão de treino. | Pipeline treina e gera pontuações a partir de uma amostra de validação. |
| 8 | Implementar a validação cruzada estratificada e rodar o `DummyClassifier` como referência. Registrar Average Precision e documentar o comportamento de uma regra que sempre prevê ausência de compra. | Resultado de referência salvo e divisões de validação reproduzíveis. |
| 9 | Treinar a regressão logística nas mesmas divisões e comparar Average Precision. Usar as pontuações fora da dobra para explorar precisão, revocação e F1 em diferentes limiares. | Tabela comparativa com métricas de validação e curva precisão–revocação. |
| 10 | Rodar o fluxo completo em ambiente limpo, registrar as dependências e revisar o README. Reservar o restante do dia para corrigir falhas de leitura, tipos ou execução. | Outra pessoa consegue reproduzir os resultados de validação seguindo o README. |

**Marco da semana.** A referência e a regressão logística rodam pelo mesmo protocolo. O teste final continua reservado.

## Semana 3 — Experimentos, avaliação e análise de erros

| Dia | Atividades | Evidência de conclusão |
|---|---|---|
| 11 | Implementar a floresta aleatória e avaliá-la nas mesmas divisões de validação. Registrar Average Precision e o custo de execução. | Resultados dos três modelos em uma tabela comparável. |
| 12 | Rodar uma busca limitada de hiperparâmetros. Comparar a média e a variação das métricas entre as divisões. Registrar a justificativa para escolher o modelo, incluindo simplicidade se o desempenho for próximo. | Configuração e escolha do modelo registradas antes da avaliação final. |
| 13 | Definir o limiar com as pontuações de validação. Usar F1 como critério inicial e verificar o efeito sobre falsos positivos e falsos negativos. Registrar a decisão e o limiar escolhido. | Limiar fixado e justificativa baseada nos resultados de validação. |
| 14 | Reajustar o pipeline escolhido com toda a partição de desenvolvimento e aplicar o limiar fixado ao conjunto de teste. Salvar pipeline, configuração, métricas e matriz de confusão. | Resultado final reproduzível com Average Precision, precisão, revocação e F1. |
| 15 | Examinar falsos positivos e falsos negativos. Comparar resultados por tipo de visitante quando houver exemplos suficientes. Redigir a análise sobre privacidade, limites da base e diferença entre compra observada e intenção. | Casos de erro selecionados para a apresentação e seção de limitações redigida. |

**Marco da semana.** Modelo e limiar estão definidos. Os resultados de validação usados na comparação e os resultados finais de teste estão identificados no relatório.

## Semana 4 — Protótipo, documentação e apresentação

| Dia | Atividades | Evidência de conclusão |
|---|---|---|
| 16 | Criar a interface local no Streamlit. Carregar o pipeline treinado e oferecer um seletor de sessões históricas. Exibir a pontuação, a classe prevista e o desfecho observado. | Uma sessão selecionada pode ser avaliada pela interface sem novo treinamento. |
| 17 | Adicionar o formulário e validar campos como quantidade de páginas e durações. Conferir que formulário e exemplos usam as mesmas entradas do treinamento. Testar um caso válido e entradas inválidas. | Formulário funcional com mensagens nos campos inválidos. |
| 18 | Finalizar README, licença do código e atribuição do dataset. Produzir o relatório curto em Markdown ou PDF de até três páginas. Revisar o repositório na organização do IFSC. | Código, instruções, métricas, relatório e licenças disponíveis no repositório. |
| 19 | Preparar e ensaiar a apresentação. Mostrar ao menos um acerto e um erro. Usar um gráfico de validação para ilustrar o efeito de mudar o limiar. Preparar capturas de tela como alternativa caso a execução ao vivo falhe. | Ensaio entre 10 e 15 minutos e exemplos prontos para a demonstração. |
| 20 | Executar novamente as instruções do README a partir de uma cópia limpa. Confirmar que as métricas são reproduzidas, que a interface funciona e que o repositório está acessível. Corrigir os problemas restantes e fazer o ensaio final. | Entrega conferida de ponta a ponta e apresentação pronta. |

**Marco da semana.** Outra pessoa consegue obter os dados, treinar o modelo, reproduzir os resultados e abrir o protótipo seguindo a documentação.

## Roteiro da apresentação

| Tempo | Conteúdo |
|---|---|
| 2 min | Problema, motivação e pergunta de pesquisa. |
| 3 min | Dados, desbalanceamento, preparação e modelos comparados. |
| 5 min | Demo com sessão histórica, formulário e leitura da pontuação. |
| 3 min | Resultados, erros, limitações e próximos passos. |

## Conferência final

- [ ] Repositório na organização do IFSC, com código, dependências, licença MIT ou Apache-2.0 e atribuição da base.
- [ ] README com problema, fonte e tratamento dos dados, modelos, métricas e passos de execução.
- [ ] Modelo avaliado em um teste reservado e limiar definido na validação.
- [ ] Protótipo abre localmente e mostra previsões com exemplos históricos e entradas do formulário.
- [ ] Relatório curto inclui escopo, requisitos, resultados e análise ética.
- [ ] Apresentação ensaiada dentro do tempo e demonstração pronta.

[Dados do projeto no UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/468/online%2Bshoppers%2Bpurchasing%2Bintention%2Bdataset)

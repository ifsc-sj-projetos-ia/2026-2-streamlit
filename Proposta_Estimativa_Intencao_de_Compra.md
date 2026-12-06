# Proposta de projeto — Estimativa de intenção de compra em loja virtual

O projeto propõe um **protótipo de Machine Learning que estima a chance de uma sessão de navegação terminar em compra**. A partir de informações como quantidade de páginas de produto visitadas, tempo de navegação e tipo de visitante, o sistema gera uma pontuação de conversão. A demonstração permite selecionar sessões históricas e comparar a estimativa do modelo com o que realmente aconteceu.

## 1. Problema e objetivos

Uma loja virtual recebe visitas com comportamentos diferentes. Algumas pessoas consultam um único produto, outras pesquisam vários itens e apenas uma parte conclui a compra. O problema é descobrir **até que ponto os sinais de navegação ajudam a distinguir sessões com e sem compra**.

**Pergunta de pesquisa.** Uma floresta aleatória identifica sessões que terminam em compra melhor que uma regressão logística quando ambas usam o mesmo conjunto de sinais de navegação?

**Objetivo geral.** Construir e avaliar um classificador binário de conversão por sessão, com treinamento reproduzível e uma interface local para demonstrar os resultados.

**Objetivos específicos**

- Examinar a qualidade dos dados, a distribuição das variáveis e o desbalanceamento entre compras e não compras.
- Comparar uma referência simples, uma regressão logística e uma floresta aleatória.
- Verificar como o limiar de classificação afeta a quantidade de compras identificadas e de alertas incorretos.
- Documentar os erros, os limites de aplicação e as instruções para reproduzir o experimento.

## 2. Escopo e dados

A base **Online Shoppers Purchasing Intention**, do UCI Machine Learning Repository, contém **12.330 sessões**, das quais **1.908 terminaram em compra**, cerca de 15,5%. A variável `Revenue` indica se houve compra. Os dados incluem contagens de páginas visitadas, duração por categoria, mês, fim de semana e tipo de visitante. A base usa licença CC BY 4.0 e deve ser citada no repositório. [Base e documentação do UCI](https://archive.ics.uci.edu/dataset/468/online%2Bshoppers%2Bpurchasing%2Bintention%2Bdataset)

| Elemento | Decisão proposta |
|---|---|
| **Unidade de análise** | Uma sessão de navegação. |
| **Entradas iniciais** | Quantidade de páginas administrativas, informativas e de produto, duração por categoria, mês, fim de semana e tipo de visitante. |
| **Saída** | Pontuação de conversão e classe prevista, de acordo com um limiar definido na validação. |
| **Usuário do protótipo** | Uma pessoa analisando exemplos de sessões e os resultados dos modelos. |
| **Ambiente** | Treinamento em Python e demonstração local com Streamlit. O escopo cobre avaliação histórica e deixa a integração com uma loja real para trabalho futuro. |

**Decisão metodológica importante.** O modelo principal deixará `PageValues` de fora porque essa variável sintetiza valor associado a transações. Para usá-la de forma confiável, seria preciso confirmar que seu cálculo emprega apenas dados anteriores à sessão avaliada. O protótipo também trabalha com resumos de sessão. Assim, o resultado responde à pergunta sobre conversão **com as informações disponíveis na base**, e uma previsão nos primeiros minutos exigiria eventos com marcação de tempo e uma avaliação específica. [Descrição das variáveis do UCI](https://archive.ics.uci.edu/dataset/468/online%2Bshoppers%2Bpurchasing%2Bintention%2Bdataset)

## 3. Arquitetura

O projeto terá dois fluxos. O **treinamento** lê o CSV, prepara os dados, compara os modelos e salva o pipeline escolhido. A **demonstração** carrega esse pipeline e aplica exatamente o mesmo pré-processamento usado no treino.

```mermaid
flowchart LR
    A[CSV público] --> B[Validação e divisão dos dados]
    B --> C[Treinamento e seleção do modelo]
    C --> D[Pipeline salvo]
    C --> E[Métricas no conjunto de teste]
    F[Sessão de exemplo ou formulário] --> G[Interface Streamlit]
    D --> G
    E --> G
    G --> H[Pontuação e classe prevista]
```

- **Dados e preparação.** Python e pandas para validar colunas, conferir tipos e valores, investigar duplicatas e gerar a análise exploratória.
- **Treinamento.** Um `Pipeline` do scikit-learn transforma as variáveis categóricas e aplica as etapas adequadas a cada modelo. As transformações são ajustadas apenas com dados de treino.
- **Artefatos.** O treinamento gera o pipeline salvo, a tabela comparativa de métricas e a matriz de confusão. A interface usa esses arquivos para prever e mostrar resultados sem repetir o treinamento.
- **Interface.** O Streamlit oferece sessões de exemplo e um formulário. O resultado histórico, quando disponível, aparece ao lado da previsão e fica fora das entradas do modelo. A execução local dispensa API e banco de dados para a entrega acadêmica.

## 4. Requisitos

| ID | Tipo | Requisito |
|---|---|---|
| RF01 | Funcional | Carregar a base e validar as colunas de entrada e o rótulo de compra. |
| RF02 | Funcional | Treinar a referência, a regressão logística e a floresta aleatória com o mesmo protocolo de avaliação. |
| RF03 | Funcional | Gerar uma tabela de métricas e uma matriz de confusão para o modelo escolhido. |
| RF04 | Funcional | Permitir ao usuário selecionar uma sessão de exemplo ou preencher um formulário com os dados de navegação. |
| RF05 | Funcional | Exibir a pontuação, a classe prevista e, quando disponível, o desfecho real da sessão. |
| RF06 | Funcional | Validar entradas inválidas, como uma duração negativa, e indicar o campo que precisa ser corrigido. |
| RNF01 | Reprodutibilidade | Fixar versões das dependências e a semente aleatória. Documentar como obter os dados, treinar e abrir a interface. |
| RNF02 | Execução | Rodar localmente em CPU. |
| RNF03 | Organização | Manter preparação, treinamento e interface em módulos próprios. |
| RNF04 | Privacidade e licenciamento | Usar a base pública no protótipo, evitar coleta de identificadores pela interface e creditar os autores dos dados. Publicar o código sob MIT ou Apache-2.0. |

## 5. Experimentos e critérios de avaliação

1. **Separar treino e teste.** Reservar 20% das sessões para o teste final, preservando a proporção de compras. Usar validação cruzada estratificada nos 80% restantes para comparar modelos e ajustar hiperparâmetros. Definir o limiar usando os resultados de validação e aplicá-lo ao teste final.
2. **Treinar três referências.** Usar um `DummyClassifier` como referência sem aprendizado dos padrões de navegação, regressão logística como primeiro modelo treinado e floresta aleatória para testar se relações não lineares melhoram a classificação.
3. **Medir o desempenho da classe de compra.** Usar **Average Precision** como métrica principal de comparação e apresentar precisão, revocação, F1 e matriz de confusão no limiar escolhido. A acurácia entra como complemento. Na base completa, classificar todas as sessões como “sem compra” daria cerca de 84,5% de acurácia e identificaria zero compras. [Distribuição das classes no UCI](https://archive.ics.uci.edu/dataset/468/online%2Bshoppers%2Bpurchasing%2Bintention%2Bdataset)
4. **Investigar os erros.** Examinar sessões sem compra que receberam pontuação alta e sessões com compra que receberam pontuação baixa. Comparar o desempenho por tipo de visitante quando houver casos suficientes em cada grupo.
5. **Interpretar a pontuação.** Exibi-la como pontuação do modelo. Para apresentá-la como probabilidade, verificar a calibração e, se necessário, ajustá-la usando somente dados de treino e validação.

O resultado esperado é descobrir **quanto os modelos melhoram em relação à referência simples e qual troca fazem entre precisão e revocação**. A proposta não pressupõe que a floresta aleatória vá vencer. Se os resultados forem próximos, a regressão logística será uma escolha defensável pela facilidade de interpretação.

## 6. Ética e limitações

- **O rótulo mede compra observada.** Uma pessoa pode ter interesse e desistir pelo frete, pela falta de estoque ou por pretender comprar depois. A previsão descreve um provável desfecho da sessão.
- **O desempenho pode variar entre públicos e lojas.** O padrão de navegação de visitantes novos pode diferir do de visitantes recorrentes. O teste com sessões da mesma base mede o desempenho naquele conjunto. Uma loja diferente exigiria validação própria.
- **Os erros têm consequências diferentes.** Um falso positivo sinaliza interesse em uma sessão que não converte. Um falso negativo deixa passar uma sessão que converte. Essa diferença justifica apresentar os dois tipos de erro na demonstração.
- **O protótipo tem finalidade acadêmica.** As pontuações servem para explorar resultados e limitações. Usá-las para acionar ofertas ou decisões sobre clientes exigiria uma avaliação adicional.

## 7. Cronograma e aderência ao enunciado

| Semana | Trabalho | Resultado verificável |
|---|---|---|
| **1 — Escopo e dados** | Definir a pergunta, obter o CSV, descrever as variáveis e analisar o desbalanceamento. | Base documentada e análise exploratória inicial. |
| **2 — Preparação e baseline** | Validar entradas, definir a divisão e implementar o pré-processamento, o `DummyClassifier` e a regressão logística. | Treinamento reproduzível e primeiras métricas de validação. |
| **3 — Experimentos** | Treinar a floresta aleatória, comparar modelos, escolher o limiar e avaliar o modelo selecionado no teste. | Tabela de resultados, matriz de confusão e análise de erros. |
| **4 — Protótipo e apresentação** | Finalizar a interface, documentar a execução e ensaiar a demonstração. | Repositório do IFSC, relatório curto e apresentação pronta. |

O projeto cobre os cinco critérios do trabalho. A análise exploratória e a preparação atendem **dados (20%)**. O pipeline e as instruções de execução atendem **implementação e reprodutibilidade (25%)**. A comparação com a referência e a análise de erros atendem **modelagem e experimentos (25%)**. A discussão sobre privacidade, viés e aplicação cobre **ética (10%)**. A interface dá suporte à **apresentação e demonstração (20%)**. [Especificação do projeto ICD/ADS](Especificacao_Projeto_ICD_ADS.docx)

## 8. Entregáveis e demonstração

- **Repositório na organização do IFSC.** Código, dependências, licença aberta e README com problema, fonte e tratamento dos dados, modelos, resultados e instruções do download à execução do protótipo.
- **Relatório curto.** Markdown no repositório ou PDF de até três páginas, com escopo, requisitos funcionais, método, resultados e limitações éticas.
- **Apresentação de 13 minutos.** Dois minutos para problema e motivação, três para dados e abordagem, cinco para a demonstração e três para resultados e limitações. Na demo, mostre uma compra identificada corretamente, uma compra que o modelo deixou passar e o que muda quando se altera o limiar. [Especificação do projeto ICD/ADS](Especificacao_Projeto_ICD_ADS.docx)

**Entrega mínima para considerar o projeto concluído.** Outra pessoa consegue seguir o README, treinar os modelos, reproduzir as métricas e abrir a interface para avaliar uma sessão. Na apresentação, o grupo consegue explicar por que a acurácia sozinha seria insuficiente e o que os erros revelam sobre o uso do modelo.

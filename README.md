# Estimativa de intenção de compra em loja virtual

O projeto avalia se sinais de navegação ajudam a identificar sessões que terminam em compra. O protótipo em Streamlit aplica a floresta aleatória selecionada na validação e permite comparar previsões com desfechos históricos ou simular uma sessão.

[Proposta](Proposta_Estimativa_Intencao_de_Compra.md) · [Cronograma](Cronograma_Estimativa_Intencao_de_Compra.md)

## Preparação

Execute os comandos na raiz do projeto com Python 3.12.

### macOS e Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
mkdir -p data
curl -fL https://archive.ics.uci.edu/static/public/468/data.csv -o data/online_shoppers_intention.csv
python -m pip install -r requirements.txt
```

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
New-Item -ItemType Directory -Force data | Out-Null
Invoke-WebRequest 'https://archive.ics.uci.edu/static/public/468/data.csv' -OutFile data/online_shoppers_intention.csv
python -m pip install -r requirements.txt
```

Mantenha o ambiente virtual ativado para os comandos a seguir.

### Análise exploratória

Para executar o notebook, instale o Jupyter e inicie-o na raiz do projeto.

```bash
python -m pip install notebook
python -m notebook
```

Abra `notebooks/01_exploracao.ipynb` e execute todas as células. O notebook localiza a raiz tanto quando iniciado nela quanto quando iniciado na pasta `notebooks`.

## Como reproduzir a validação da Semana 2

Com o CSV no local indicado e as dependências instaladas, rode na raiz do projeto.

```bash
python validacao.py
```

O script gera a [tabela de métricas](resultados/validacao_semana_2.md) e a [curva precisão–revocação](resultados/precisao_revocacao.png). Os modelos usam as mesmas cinco dobras estratificadas e agrupadas. A regressão ajusta a escala das entradas numéricas e a codificação das categorias dentro de cada treino. As pontuações para a tabela são geradas fora da dobra de treino, e a partição de teste fica reservada para a Semana 3.

## Como reproduzir o experimento da Semana 3

Use o mesmo ambiente e CSV das etapas anteriores.

```bash
python experimento.py
```

O script compara configurações da regressão logística e da floresta aleatória com o Dummy nas mesmas cinco dobras da Semana 2. A seleção usa a média de Average Precision por dobra e prefere a regressão se a diferença em relação ao melhor modelo for de até 0,005. O limiar maximiza F1 nas previsões fora da dobra. Depois de fixar as duas escolhas, o script reajusta o pipeline e mede o desempenho no teste reservado.

O [relatório da Semana 3](resultados/semana_3/avaliacao.md) traz a comparação, a matriz de confusão, exemplos de erros e as limitações. O arquivo `resultados/semana_3/modelo.joblib` guarda o pipeline, a lista de entradas e o limiar para a interface. Gere esse arquivo localmente com o script antes de carregá-lo.

As métricas publicadas neste repositório usam a execução de referência com Python 3.12 no macOS (Apple Silicon) e as versões numéricas fixadas em `requirements.txt`. Antes da defesa, compare o relatório gerado e as métricas do simulador com os números que você vai apresentar.

## Como abrir a demonstração

Com o CSV e as dependências disponíveis, gere o modelo e a análise da validação antes de iniciar o Streamlit.

```bash
python experimento.py
python analise_validacao.py
python -m streamlit run app.py
```

Abra o endereço local exibido no terminal. Use **Sessões históricas** para comparar a previsão com o desfecho, **Simular sessão** para testar outras entradas, **Avaliação** para ver a matriz de confusão e o efeito do limiar ou **Análise da validação** para explorar o simulador de capacidade.

## Análise da validação

O comando `python analise_validacao.py` gera os dados do simulador de capacidade, da comparação por grupos de variáveis e do diagnóstico por visitante. Abra **Análise da validação** no aplicativo. As três análises usam as pontuações fora da dobra das sessões de desenvolvimento. Na comparação de variáveis, apenas as entradas mudam. No simulador, empates de pontuação são decididos pelo índice no CSV e a referência ao acaso usa a taxa de compra do desenvolvimento.

## Testes automatizados

Para verificar a divisão e todos os fluxos da interface, execute estes comandos na raiz do projeto.

```bash
python experimento.py
python analise_validacao.py
python -m unittest discover -s tests -v
```

Os testes usam o CSV, o pipeline, os gráficos locais e `resultados/analise_validacao.json`. O Streamlit executa as interações em modo de teste, sem precisar abrir um navegador.

## Entrega acadêmica

- [Relatório curto](Relatorio.md)
- [Roteiro da apresentação e demonstração](Apresentacao.md)
- [Licença MIT do código](LICENSE). A base mantém sua licença CC BY 4.0.

## Dados e recorte


Cada linha resume uma sessão. `Revenue` indica se a sessão terminou em compra. O experimento usa a contagem de páginas administrativas, informativas e de produto e a duração em cada categoria, além de `Month`, `VisitorType` e `Weekend`. `PageValues` fica fora porque seu cálculo está associado a transações e a disponibilidade dessa informação no momento da previsão precisaria ser demonstrada.

A divisão usa a primeira de cinco dobras estratificadas por classe, com semente 42, como teste. Sessões com as mesmas entradas ficam juntas, mesmo quando têm rótulos diferentes. O CSV é preservado e a proporção de teste fica próxima de 20%. A análise exploratória usa a partição de desenvolvimento. A base traz resumos históricos e não permite validar previsões feitas nos primeiros minutos de uma sessão.

**Fonte dos dados.** Sakar, C. e Kastro, Y. (2018). *Online Shoppers Purchasing Intention Dataset*. UCI Machine Learning Repository. DOI 10.24432/C5F88Q. Licença CC BY 4.0. [Página da base](https://archive.ics.uci.edu/dataset/468/online%2Bshoppers%2Bpurchasing%2Bintention%2Bdataset)

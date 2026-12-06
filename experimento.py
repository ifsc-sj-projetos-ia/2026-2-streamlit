"""Seleciona o modelo e o limiar no desenvolvimento e avalia o teste final."""

from itertools import product
from time import perf_counter

import joblib
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    ConfusionMatrixDisplay, average_precision_score, confusion_matrix,
    precision_recall_curve, precision_recall_fscore_support,
)
from sklearn.model_selection import cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from dados import ALVO, CATEGORICAS, ENTRADAS, NUMERICAS, SEMENTE, carregar_base, dividir_base
from validacao import RESULTADOS, criar_dobras, criar_regressao_logistica, plt

SAIDA = RESULTADOS / "semana_3"
MODELO_SALVO = SAIDA / "modelo.joblib"
MARGEM_SIMPLICIDADE = 0.005


def candidatos():
    yield "Dummy", "classe mais frequente", DummyClassifier(strategy="most_frequent")
    for c in (1.0, 0.1, 10.0):
        modelo = criar_regressao_logistica().set_params(logisticregression__C=c)
        yield "Regressão logística", f"C={c}", modelo
    for profundidade, folha in product((8, None), (5, 20)):
        preparo = ColumnTransformer([
            ("numericas", "passthrough", NUMERICAS),
            ("categoricas", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
        ])
        floresta = RandomForestClassifier(
            n_estimators=100, max_depth=profundidade, min_samples_leaf=folha,
            random_state=SEMENTE, n_jobs=1,
        )
        yield "Floresta aleatória", f"100 árvores, profundidade={profundidade}, folha mínima={folha}", make_pipeline(preparo, floresta)


def comparar(desenvolvimento):
    x = desenvolvimento[ENTRADAS]
    y = desenvolvimento[ALVO].astype(int)
    dobras = criar_dobras(desenvolvimento)
    resultados = []
    for nome, configuracao, modelo in candidatos():
        inicio = perf_counter()
        escores = cross_val_predict(modelo, x, y, cv=dobras, method="predict_proba")[:, 1]
        ap = [average_precision_score(y.iloc[val], escores[val]) for _, val in dobras]
        resultados.append(dict(nome=nome, configuracao=configuracao, modelo=modelo,
                               escores=escores, media=float(np.mean(ap)),
                               desvio=float(np.std(ap)), segundos=perf_counter() - inicio))

    modelos = resultados[1:]
    melhor = max(modelos, key=lambda item: item["media"])
    logistica = max((m for m in modelos if m["nome"] == "Regressão logística"),
                    key=lambda item: item["media"])
    escolhido = logistica if melhor["media"] - logistica["media"] <= MARGEM_SIMPLICIDADE else melhor

    precisao, revocacao, limiares = precision_recall_curve(y, escolhido["escores"])
    f1 = 2 * precisao[:-1] * revocacao[:-1] / np.maximum(precisao[:-1] + revocacao[:-1], 1e-15)
    # Em empate, use o maior limiar entre os que maximizam F1.
    indice = len(f1) - 1 - int(np.argmax(f1[::-1]))
    return resultados, escolhido, float(limiares[indice])


def descrever_metricas(y, escores, limiar):
    predicoes = escores >= limiar
    precisao, revocacao, f1, _ = precision_recall_fscore_support(
        y, predicoes, average="binary", zero_division=0,
    )
    vn, fp, fn, vp = confusion_matrix(y, predicoes, labels=[0, 1]).ravel()
    return f"{precisao:.4f} | {revocacao:.4f} | {f1:.4f} | {vn} | {fp} | {fn} | {vp}"


def relatar(desenvolvimento, teste, resultados, escolhido, limiar, escores_teste):
    y_val = desenvolvimento[ALVO].astype(int)
    y_teste = teste[ALVO].astype(int)
    predicoes = escores_teste >= limiar
    linhas = [
        "# Resultados da Semana 3", "",
        "## Validação e seleção", "",
        "Cinco dobras estratificadas e agrupadas, com as mesmas divisões da Semana 2.",
        "A seleção usa a média de Average Precision (AP) por dobra. O desvio padrão descreve a variação entre dobras.",
        "Entre os modelos treinados, a regressão tem preferência se ficar até 0,005 AP abaixo do melhor.",
        "",
        "| Modelo | Configuração | AP média | Desvio padrão | Tempo (s) |",
        "|---|---|---:|---:|---:|",
    ]
    for r in resultados:
        linhas.append(f"| {r['nome']} | {r['configuracao']} | {r['media']:.4f} | {r['desvio']:.4f} | {r['segundos']:.2f} |")
    linhas.extend([
        "",
        f"**Modelo selecionado.** {escolhido['nome']} ({escolhido['configuracao']}).",
        f"**Limiar selecionado.** {limiar:.8f}, pelo maior F1 nas pontuações fora da dobra.",
        "",
        "| Limiar | Precisão | Revocação | F1 | VN | FP | FN | VP |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        f"| 0,50 | {descrever_metricas(y_val, escolhido['escores'], 0.50)} |",
        f"| Selecionado | {descrever_metricas(y_val, escolhido['escores'], limiar)} |",
        "",
        "## Teste reservado", "",
        f"O pipeline foi reajustado nas {len(desenvolvimento)} sessões de desenvolvimento com a configuração selecionada.",
        f"O teste contém {len(teste)} sessões. A AP do modelo nesse conjunto foi **{average_precision_score(y_teste, escores_teste):.4f}**.",
        "",
        "| Precisão | Revocação | F1 | VN | FP | FN | VP |",
        "|---:|---:|---:|---:|---:|---:|---:|",
        f"| {descrever_metricas(y_teste, escores_teste, limiar)} |",
        "",
        "![Matriz de confusão do teste](matriz_confusao.png)",
        "",
        "## Análise de erros", "",
        "As linhas abaixo identificam casos pelo índice de origem no CSV, começando em zero.",
        "Foram escolhidos o falso positivo com maior pontuação e o falso negativo com menor pontuação, quando presentes.",
        "",
        "| Caso | Índice | Tipo de visitante | Páginas de produto | Duração em páginas de produto | Pontuação |",
        "|---|---:|---|---:|---:|---:|",
    ])
    for nome, mascara, ordem in (
        ("Falso positivo", (y_teste == 0) & predicoes, np.argmax),
        ("Falso negativo", (y_teste == 1) & ~predicoes, np.argmin),
    ):
        posicoes = np.flatnonzero(mascara)
        if posicoes.size:
            i = posicoes[ordem(escores_teste[posicoes])]
            sessao = teste.iloc[i]
            linhas.append(f"| {nome} | {teste.index[i]} | {sessao['VisitorType']} | {sessao['ProductRelated']} | {sessao['ProductRelated_Duration']:.1f} | {escores_teste[i]:.4f} |")
    linhas.extend([
        "",
        "O primeiro caso mostra que um padrão de navegação associado a compras pode ocorrer mesmo quando a sessão termina sem conversão.",
        "O segundo mostra que uma compra pode ocorrer com sinais que o modelo pontua como fracos. Os registros não revelam a causa desses erros.",
        "",
        "| Tipo de visitante | Sessões | Compras | Precisão | Revocação | F1 | VN | FP | FN | VP |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for visitante, posicoes in teste.groupby("VisitorType").indices.items():
        rotulos = y_teste.iloc[posicoes]
        compras = int(rotulos.sum())
        metricas = (descrever_metricas(rotulos, escores_teste[posicoes], limiar)
                    if min(compras, len(rotulos) - compras) >= 20 else "— | — | — | — | — | — | —")
        linhas.append(f"| {visitante} | {len(rotulos)} | {compras} | {metricas} |")
    linhas.extend([
        "",
        "As métricas por grupo exigem pelo menos 20 sessões de cada classe. A comparação é descritiva e depende do volume e da taxa de compra de cada grupo.",
        "",
        "## Ética e limites", "",
        "- O alvo registra compra observada. O dataset não informa a intenção declarada nem o motivo de uma desistência.",
        "- As entradas são resumos históricos. Seria necessário validar com eventos temporais para estimar conversão durante a navegação.",
        "- As pontuações não foram calibradas. O limiar maximiza F1 nesta validação e pode ter outro efeito em uma loja com perfil diferente.",
        "- O protótipo usa dados públicos e entradas agregadas. Em aplicação real, minimize a coleta de navegação e valide o desempenho em outros períodos e públicos antes de usar as pontuações em decisões sobre clientes.",
        "",
    ])
    (SAIDA / "avaliacao.md").write_text("\n".join(linhas), encoding="utf-8")
    matriz = ConfusionMatrixDisplay.from_predictions(
        y_teste, predicoes, labels=[0, 1], display_labels=["Sem compra", "Compra"],
        cmap="Blues", colorbar=False,
    )
    matriz.ax_.set(xlabel="Classe prevista", ylabel="Classe observada", title="Matriz de confusão no teste")
    matriz.figure_.savefig(SAIDA / "matriz_confusao.png", dpi=150, bbox_inches="tight")
    plt.close(matriz.figure_)
    precisao, revocacao, limiares = precision_recall_curve(y_val, escolhido["escores"])
    figura, eixo = plt.subplots(figsize=(7, 4.5), layout="constrained")
    eixo.plot(limiares, precisao[:-1], label="Precisão")
    eixo.plot(limiares, revocacao[:-1], label="Revocação")
    eixo.axvline(limiar, color="gray", linestyle="--", label=f"Limiar escolhido ({limiar:.4f})")
    eixo.set(xlabel="Limiar", ylabel="Métrica", title="Efeito do limiar na validação",
             ylim=(0, 1.02))
    eixo.legend()
    figura.savefig(SAIDA / "efeito_limiar.png", dpi=150)
    plt.close(figura)


def executar():
    desenvolvimento, teste = dividir_base(carregar_base())
    resultados, escolhido, limiar = comparar(desenvolvimento)
    pipeline = escolhido["modelo"].fit(desenvolvimento[ENTRADAS], desenvolvimento[ALVO].astype(int))
    SAIDA.mkdir(parents=True, exist_ok=True)
    joblib.dump({
        "pipeline": pipeline, "limiar": limiar, "entradas": ENTRADAS,
        "modelo": escolhido["nome"], "configuracao": escolhido["configuracao"],
    }, MODELO_SALVO, compress=3)
    escores_teste = pipeline.predict_proba(teste[ENTRADAS])[:, 1]
    relatar(desenvolvimento, teste, resultados, escolhido, limiar, escores_teste)
    print(f"Modelo: {escolhido['nome']} | Limiar: {limiar:.8f}")
    print(f"Relatório: {SAIDA / 'avaliacao.md'}")


if __name__ == "__main__":
    executar()

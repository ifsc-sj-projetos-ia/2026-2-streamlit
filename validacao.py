"""Compara os primeiros modelos apenas na partição de desenvolvimento."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    precision_recall_curve,
    precision_recall_fscore_support,
)
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from dados import (
    ALVO, CATEGORICAS, ENTRADAS, NUMERICAS, SEMENTE,
    agrupar_entradas, carregar_base, dividir_base,
)

RESULTADOS = Path(__file__).resolve().parent / "resultados"


def criar_regressao_logistica():
    preparo = ColumnTransformer([
        ("numericas", StandardScaler(), NUMERICAS),
        ("categoricas", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
    ])
    return make_pipeline(preparo, LogisticRegression(max_iter=1000))


def criar_dobras(desenvolvimento):
    entradas = desenvolvimento[ENTRADAS]
    alvo = desenvolvimento[ALVO].astype(int)
    grupos = agrupar_entradas(desenvolvimento)
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEMENTE)
    return list(cv.split(entradas, alvo, grupos))


def avaliar_modelos(desenvolvimento):
    entradas = desenvolvimento[ENTRADAS]
    alvo = desenvolvimento[ALVO].astype(int)
    dobras = criar_dobras(desenvolvimento)
    modelos = {
        "Dummy (classe mais frequente)": DummyClassifier(strategy="most_frequent"),
        "Regressão logística": criar_regressao_logistica(),
    }
    pontuacoes = {
        nome: cross_val_predict(modelo, entradas, alvo, cv=dobras, method="predict_proba")[:, 1]
        for nome, modelo in modelos.items()
    }
    return alvo, pontuacoes


def salvar_resultados(alvo, pontuacoes, pasta=RESULTADOS):
    pasta.mkdir(parents=True, exist_ok=True)
    linhas = [
        "# Comparação inicial dos modelos",
        "",
        f"Validação cruzada de cinco dobras estratificadas e agrupadas em {len(alvo)} sessões.",
        "Cada sessão recebe uma pontuação de um treino que não incluiu sua dobra.",
        f"A classe de compra representa {alvo.mean():.2%} das sessões de desenvolvimento.",
        "",
        "| Modelo | Average Precision | Limiar | Precisão | Revocação | F1 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    figura, eixo = plt.subplots(figsize=(7, 4.5), layout="constrained")
    for nome, escores in pontuacoes.items():
        ap = average_precision_score(alvo, escores)
        precisao_curva, revocacao_curva, _ = precision_recall_curve(alvo, escores)
        eixo.step(revocacao_curva, precisao_curva, where="post", label=f"{nome} (AP={ap:.3f})")
        limiares = (0.50,) if nome.startswith("Dummy") else (0.25, 0.50, 0.75)
        for limiar in limiares:
            precisao, revocacao, f1, _ = precision_recall_fscore_support(
                alvo, escores >= limiar, average="binary", zero_division=0,
            )
            linhas.append(f"| {nome} | {ap:.4f} | {limiar:.2f} | {precisao:.4f} | {revocacao:.4f} | {f1:.4f} |")

    eixo.set(xlabel="Revocação", ylabel="Precisão", title="Precisão e revocação na validação",
             xlim=(0, 1), ylim=(0, 1.02))
    eixo.legend(loc="upper right")
    figura.savefig(pasta / "precisao_revocacao.png", dpi=150)
    plt.close(figura)
    linhas.extend([
        "",
        "O Dummy prevê sempre a classe majoritária (sem compra) e tem revocação zero.",
        "A precisão é registrada como zero quando o modelo não sinaliza nenhuma compra.",
        "Os limiares são exploratórios. A seleção do limiar e a avaliação final ficam para a Semana 3.",
        "",
        "![Curva de precisão e revocação](precisao_revocacao.png)",
        "",
    ])
    texto = "\n".join(linhas)
    (pasta / "validacao_semana_2.md").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    desenvolvimento, _ = dividir_base(carregar_base())
    salvar_resultados(*avaliar_modelos(desenvolvimento))

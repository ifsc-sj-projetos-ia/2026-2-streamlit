"""Análises exploratórias com previsões exclusivamente fora da dobra."""

import json

import joblib
import numpy as np
from sklearn.base import clone
from sklearn.metrics import average_precision_score
from sklearn.model_selection import cross_val_predict

from dados import ALVO, ENTRADAS, NUMERICAS, carregar_base, dividir_base
from experimento import MODELO_SALVO
from validacao import RESULTADOS, criar_dobras

ARQUIVO_ANALISE = RESULTADOS / "analise_validacao.json"


def avaliar_capacidade(registros, capacidade):
    """Calcula resultados top-k e a média esperada de uma seleção aleatória."""
    if not 0 <= capacidade <= len(registros):
        raise ValueError("Capacidade fora do intervalo de sessões.")
    ordenados = sorted(registros, key=lambda r: (-r["pontuacao"], r["indice"]))
    total = sum(r["compra"] for r in registros)
    encontradas = sum(r["compra"] for r in ordenados[:capacidade])
    return {
        "encontradas": encontradas,
        "perdidas": total - encontradas,
        "alertas": capacidade - encontradas,
        "aleatorio": capacidade * total / len(registros) if registros else 0.0,
    }


def diagnosticar(registros, limiar):
    compras = sum(r["compra"] for r in registros)
    sinalizadas = [r for r in registros if r["pontuacao"] >= limiar]
    vp = sum(r["compra"] for r in sinalizadas)
    return {
        "Sessões": len(registros), "Compras": compras,
        "Precisão": vp / len(sinalizadas) if sinalizadas else None,
        "Revocação": vp / compras if compras else None,
        "Falsos positivos": len(sinalizadas) - vp, "Falsos negativos": compras - vp,
    }


def gerar_analise():
    desenvolvimento, _ = dividir_base(carregar_base())
    artefato = joblib.load(MODELO_SALVO)
    configuracao = artefato["pipeline"]
    x = desenvolvimento[ENTRADAS]
    y = desenvolvimento[ALVO].astype(int)
    dobras = criar_dobras(desenvolvimento)
    comparacao = []
    for nome, numericas in (
        ("Contagens", NUMERICAS[::2]),
        ("Contagens e durações", NUMERICAS),
        ("Contagens, durações e contexto", None),
    ):
        pipeline = clone(configuracao)
        if numericas is not None:
            pipeline.set_params(columntransformer__transformers=[("numericas", "passthrough", numericas)])
        pontuacoes = cross_val_predict(pipeline, x, y, cv=dobras, method="predict_proba")[:, 1]
        ap = [average_precision_score(y.iloc[val], pontuacoes[val]) for _, val in dobras]
        comparacao.append({"Entradas": nome, "AP média": float(np.mean(ap)), "Desvio padrão": float(np.std(ap))})

    registros = [
        {"indice": int(indice), "compra": bool(compra), "pontuacao": float(pontuacao), "visitante": visitante}
        for indice, compra, pontuacao, visitante in zip(x.index, y, pontuacoes, x["VisitorType"], strict=True)
    ]
    analise = {"limiar": artefato["limiar"], "comparacao": comparacao, "registros": registros}
    ARQUIVO_ANALISE.parent.mkdir(exist_ok=True)
    ARQUIVO_ANALISE.write_text(json.dumps(analise, separators=(",", ":")), encoding="utf-8")
    for linha in comparacao:
        print(f"{linha['Entradas']}: AP {linha['AP média']:.4f} ± {linha['Desvio padrão']:.4f}")


if __name__ == "__main__":
    gerar_analise()

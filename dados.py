"""Carregamento e divisão da base de intenção de compra."""

from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

ARQUIVO = Path(__file__).resolve().parent / "data" / "online_shoppers_intention.csv"
NUMERICAS = [
    "Administrative",
    "Administrative_Duration",
    "Informational",
    "Informational_Duration",
    "ProductRelated",
    "ProductRelated_Duration",
]
CATEGORICAS = ["Month", "VisitorType", "Weekend"]
ENTRADAS = NUMERICAS + CATEGORICAS
ALVO = "Revenue"
SEMENTE = 42


def carregar_base(caminho=ARQUIVO):
    """Lê o CSV e verifica as colunas usadas pelo experimento."""
    base = pd.read_csv(caminho)
    colunas = ENTRADAS + [ALVO]
    faltantes = sorted(set(colunas) - set(base.columns))
    if faltantes:
        raise ValueError(f"Colunas ausentes: {', '.join(faltantes)}")
    if base[colunas].isna().any().any():
        raise ValueError("Há valores ausentes nas entradas ou no alvo.")
    if not all(pd.api.types.is_numeric_dtype(base[coluna]) for coluna in NUMERICAS):
        raise ValueError("As contagens e durações devem ser numéricas.")
    if base[NUMERICAS].isin([float("inf"), float("-inf")]).any().any() or (base[NUMERICAS] < 0).any().any():
        raise ValueError("As contagens e durações devem ser finitas e não negativas.")
    if not pd.api.types.is_bool_dtype(base[ALVO]) or base[ALVO].nunique() != 2:
        raise ValueError("Revenue deve ser booleana e conter as duas classes.")
    return base


def agrupar_entradas(base):
    return base.groupby(ENTRADAS, sort=False).ngroup()


def dividir_base(base):
    """Reserva aproximadamente 20% das sessões sem separar entradas iguais."""
    grupos = agrupar_entradas(base)
    divisao = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEMENTE)
    desenvolvimento, teste = next(divisao.split(base[ENTRADAS], base[ALVO], grupos))
    return base.iloc[desenvolvimento].copy(), base.iloc[teste].copy()

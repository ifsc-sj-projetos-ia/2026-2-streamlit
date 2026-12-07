"""Demonstração local do classificador de sessões."""

import math
import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from dados import ALVO, ARQUIVO, ENTRADAS, NUMERICAS, carregar_base, dividir_base
from analise_validacao import ARQUIVO_ANALISE, avaliar_capacidade, diagnosticar

RESULTADOS = Path(__file__).resolve().parent / "resultados"
MODELO = RESULTADOS / "semana_3" / "modelo.joblib"
CAMPOS = {
    "Administrative": "Páginas administrativas",
    "Administrative_Duration": "Tempo em páginas administrativas (s)",
    "Informational": "Páginas informativas",
    "Informational_Duration": "Tempo em páginas informativas (s)",
    "ProductRelated": "Páginas de produto",
    "ProductRelated_Duration": "Tempo em páginas de produto (s)",
    "Month": "Mês",
    "VisitorType": "Tipo de visitante",
    "Weekend": "Fim de semana",
}
VISITANTES = {
    "New_Visitor": "Novo", "Returning_Visitor": "Recorrente", "Other": "Outro",
}
MESES = {
    "Jan": "Janeiro", "Feb": "Fevereiro", "Mar": "Março", "Apr": "Abril",
    "May": "Maio", "June": "Junho", "Jul": "Julho", "Aug": "Agosto",
    "Sep": "Setembro", "Oct": "Outubro", "Nov": "Novembro", "Dec": "Dezembro",
}
CASOS = {
    "Compra identificada": "O modelo sinalizou compra e a sessão terminou em compra.",
    "Compra que o modelo deixou passar": "A sessão terminou em compra e ficou abaixo do limiar.",
    "Alerta incorreto de compra": "A sessão ultrapassou o limiar e terminou sem compra.",
    "Sessão sem compra identificada": "A sessão ficou abaixo do limiar e terminou sem compra.",
}


@st.cache_resource
def carregar_modelo(caminho, revisao):
    return joblib.load(caminho)


@st.cache_data
def carregar_sessoes(caminho, revisao):
    base = carregar_base(caminho)
    desenvolvimento, teste = dividir_base(base)
    observados = desenvolvimento["Month"].unique()
    return [mes for mes in MESES if mes in observados], teste


def pontuar(artefato, entradas):
    return artefato["pipeline"].predict_proba(entradas[artefato["entradas"]])[:, 1]


def mostrar_resultado(escore, limiar, observado=None):
    previsto = "Compra" if escore >= limiar else "Sem compra"
    with st.container(border=True):
        st.markdown("#### Resultado da sessão")
        colunas = st.columns(3 if observado is not None else 2)
        colunas[0].metric("Pontuação", f"{escore:.4f}")
        colunas[1].metric("Classe prevista", previsto)
        if observado is not None:
            colunas[2].metric("Desfecho observado", "Compra" if observado else "Sem compra")
        st.progress(float(escore), text=f"Pontuação de 0 a 1 · limiar de compra {limiar:.4f}")


def mostrar_historico(artefato, teste):
    st.header("Sessões históricas")
    st.write("Compare a classificação do modelo com o desfecho de uma sessão do teste reservado.")
    escores = pd.Series(pontuar(artefato, teste), index=teste.index)
    previstos = escores >= artefato["limiar"]
    observados = teste[ALVO]
    exemplos = {}
    for nome, mascara, ordem in (
        ("Compra identificada", previstos & observados, "idxmax"),
        ("Compra que o modelo deixou passar", ~previstos & observados, "idxmin"),
        ("Alerta incorreto de compra", previstos & ~observados, "idxmax"),
        ("Sessão sem compra identificada", ~previstos & ~observados, "idxmin"),
    ):
        if mascara.any():
            exemplos[nome] = getattr(escores[mascara], ordem)()
    caso = st.selectbox("Sessão histórica", list(exemplos), key="caso_historico")
    indice = exemplos[caso]
    mostrar_resultado(escores.loc[indice], artefato["limiar"], bool(observados.loc[indice]))
    st.caption(CASOS[caso])
    valores = teste.loc[indice, ENTRADAS].to_dict()
    valores["VisitorType"] = VISITANTES.get(valores["VisitorType"], valores["VisitorType"])
    valores["Weekend"] = "Sim" if valores["Weekend"] else "Não"
    valores["Month"] = MESES.get(valores["Month"], valores["Month"])
    with st.expander("Dados da sessão"):
        st.caption(f"Índice no CSV, começando em zero: {indice}")
        st.table(pd.DataFrame(
            [(CAMPOS[chave], str(valor)) for chave, valor in valores.items()],
            columns=["Campo", "Valor"],
        ))


def mostrar_formulario(artefato, meses):
    st.header("Simular sessão")
    st.write("Informe as páginas visitadas e o tempo gasto em cada categoria. Use zero quando nenhuma página foi visitada.")
    with st.form("nova_sessao", border=True):
        valores = {}
        for categoria in NUMERICAS[::2]:
            duracao = f"{categoria}_Duration"
            contagem, tempo = st.columns(2)
            valores[categoria] = contagem.number_input(CAMPOS[categoria], value=0, key=categoria)
            valores[duracao] = tempo.number_input(
                CAMPOS[duracao], value=0.0, step=1.0, key=duracao,
            )
        calendario, visitante = st.columns(2)
        valores["Month"] = calendario.selectbox(CAMPOS["Month"], meses, format_func=MESES.get)
        valores["VisitorType"] = visitante.selectbox(
            CAMPOS["VisitorType"], list(VISITANTES), format_func=VISITANTES.get,
        )
        valores["Weekend"] = st.checkbox(CAMPOS["Weekend"])
        enviado = st.form_submit_button("Avaliar sessão", type="primary")
    if enviado:
        invalidos = [
            CAMPOS[campo] for campo in NUMERICAS
            if not math.isfinite(valores[campo]) or valores[campo] < 0
        ]
        if invalidos:
            st.error(f"Informe valores finitos e não negativos em {', '.join(invalidos)}.")
            return
        duracoes_sem_paginas = [
            CAMPOS[f"{categoria}_Duration"]
            for categoria in NUMERICAS[::2]
            if valores[categoria] == 0 and valores[f"{categoria}_Duration"] > 0
        ]
        if duracoes_sem_paginas:
            st.error(
                "A duração deve ser zero nas categorias sem páginas visitadas. "
                f"Revise os campos {', '.join(duracoes_sem_paginas)}."
            )
            return
        escore = pontuar(artefato, pd.DataFrame([valores]))[0]
        mostrar_resultado(escore, artefato["limiar"])


def main():
    st.set_page_config(page_title="Intenção de compra", layout="wide")
    st.title("Estimativa de intenção de compra")
    if not MODELO.is_file() or not ARQUIVO.is_file():
        st.error("Obtenha o CSV e execute experimento.py conforme o README antes de iniciar a demonstração.")
        st.stop()
    artefato = carregar_modelo(MODELO, MODELO.stat().st_mtime_ns)
    meses, teste = carregar_sessoes(ARQUIVO, ARQUIVO.stat().st_mtime_ns)
    with st.sidebar:
        modo = st.radio(
            "Modo de análise",
            ["Sessões históricas", "Simular sessão", "Avaliação", "Análise da validação"],
            key="modo",
        )
        st.divider()
        st.markdown(f"**{artefato['modelo']}**")
        st.caption("A pontuação do modelo não foi calibrada como probabilidade.")
    if modo == "Sessões históricas":
        mostrar_historico(artefato, teste)
    elif modo == "Simular sessão":
        mostrar_formulario(artefato, meses)
    elif modo == "Análise da validação":
        mostrar_analise()
    else:
        st.header("Avaliação do modelo")
        teste_final, validacao = st.tabs(["Teste reservado", "Limiar na validação"])
        with teste_final:
            st.write("Compare as classes previstas com os desfechos observados nas sessões de teste.")
            mostrar_grafico("matriz_confusao.png")
        with validacao:
            st.write("Veja como precisão e revocação variam. A linha tracejada marca o limiar escolhido antes do teste.")
            mostrar_grafico("efeito_limiar.png")


def mostrar_grafico(nome):
    arquivo = RESULTADOS / "semana_3" / nome
    if arquivo.is_file():
        st.image(arquivo, width=720)
    else:
        st.info("Execute experimento.py para gerar este gráfico.")


@st.cache_data
def ler_analise(caminho, revisao):
    return json.loads(caminho.read_text(encoding="utf-8"))


def mostrar_analise():
    st.header("Análise da validação")
    if not ARQUIVO_ANALISE.is_file():
        st.info("Execute analise_validacao.py para gerar os resultados da validação.")
        return
    analise = ler_analise(ARQUIVO_ANALISE, ARQUIVO_ANALISE.stat().st_mtime_ns)
    registros = analise["registros"]
    st.caption(f"{len(registros):,} sessões de desenvolvimento com pontuações fora da dobra.")
    capacidade, variaveis, visitantes = st.tabs(["Capacidade", "Grupos de variáveis", "Tipos de visitante"])
    with capacidade:
        st.write("Escolha quantas sessões a loja pode revisar. O simulador prioriza as maiores pontuações.")
        quantidade = st.slider("Sessões a revisar", 1, len(registros), min(50, len(registros)), key="capacidade")
        resultado = avaliar_capacidade(registros, quantidade)
        for coluna, (rotulo, valor) in zip(st.columns(4), (
            ("Compras encontradas", resultado["encontradas"]),
            ("Compras perdidas", resultado["perdidas"]),
            ("Alertas incorretos", resultado["alertas"]),
            ("Compras ao acaso (média)", f"{resultado['aleatorio']:.1f}"),
        ), strict=True):
            coluna.metric(rotulo, valor)
        st.caption("A referência aleatória é o número esperado de compras ao selecionar a mesma quantidade de sessões ao acaso.")
    with variaveis:
        st.write("Mesma configuração da floresta e mesmas cinco dobras. A tabela mostra a Average Precision média por grupo de entradas.")
        st.dataframe(pd.DataFrame(analise["comparacao"]).round(4), hide_index=True)
    with visitantes:
        limiar = analise["limiar"]
        st.write(f"Resultados por grupo no limiar {limiar:.4f}. Grupos pequenos têm estimativas mais instáveis.")
        resumo = []
        for codigo, visitante in VISITANTES.items():
            grupo = [r for r in registros if r["visitante"] == codigo]
            resumo.append({"Visitante": visitante, **diagnosticar(grupo, limiar)})
        st.dataframe(pd.DataFrame(resumo), hide_index=True, column_config={
            "Precisão": st.column_config.NumberColumn(format="percent"),
            "Revocação": st.column_config.NumberColumn(format="percent"),
        })
        selecionado = st.selectbox("Tipo de visitante para examinar erros", list(VISITANTES),
                                   format_func=VISITANTES.get)
        grupo = [r for r in registros if r["visitante"] == selecionado]
        fp = max((r for r in grupo if not r["compra"] and r["pontuacao"] >= limiar),
                 key=lambda r: r["pontuacao"], default=None)
        fn = min((r for r in grupo if r["compra"] and r["pontuacao"] < limiar),
                 key=lambda r: r["pontuacao"], default=None)
        for nome, caso in (("Alerta incorreto", fp), ("Compra perdida", fn)):
            if caso is not None:
                st.write(f"**{nome}** · Índice no CSV {caso['indice']} · Pontuação {caso['pontuacao']:.4f}")


if __name__ == "__main__":
    main()

import unittest
from pathlib import Path
from unittest.mock import patch

import joblib
import pandas as pd
from streamlit.testing.v1 import AppTest

from dados import ALVO, ENTRADAS, agrupar_entradas, carregar_base, dividir_base
from analise_validacao import ARQUIVO_ANALISE, avaliar_capacidade, diagnosticar
from validacao import criar_dobras

RAIZ = Path(__file__).resolve().parents[1]
MODELO = RAIZ / "resultados" / "semana_3" / "modelo.joblib"


class TesteDados(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = carregar_base()
        cls.desenvolvimento, cls.teste = dividir_base(cls.base)

    def test_teste_reservado_sem_sobreposicao(self):
        desenvolvimento, teste = self.desenvolvimento, self.teste
        self.assertEqual(len(desenvolvimento) + len(teste), len(self.base))
        self.assertTrue(desenvolvimento.index.intersection(teste.index).empty)
        self.assertTrue(desenvolvimento[ENTRADAS].merge(teste[ENTRADAS]).empty)
        self.assertAlmostEqual(len(teste) / len(self.base), 0.20, delta=0.01)
        self.assertAlmostEqual(teste[ALVO].mean(), desenvolvimento[ALVO].mean(), delta=0.02)
        repeticao = dividir_base(self.base)[1]
        self.assertTrue(teste.index.equals(repeticao.index))

    def test_dobras_mantem_grupos_e_cobrem_desenvolvimento(self):
        grupos = agrupar_entradas(self.desenvolvimento)
        validados = []
        for treino, validacao in criar_dobras(self.desenvolvimento):
            self.assertTrue(set(grupos.iloc[treino]).isdisjoint(grupos.iloc[validacao]))
            self.assertEqual(self.desenvolvimento.iloc[validacao][ALVO].nunique(), 2)
            validados.extend(validacao)
        self.assertEqual(sorted(validados), list(range(len(grupos))))


class TesteAnalise(unittest.TestCase):
    def test_capacidade_resolve_empate_e_compara_com_acaso(self):
        registros = [
            {"indice": 2, "compra": False, "pontuacao": 0.8},
            {"indice": 1, "compra": True, "pontuacao": 0.8},
            {"indice": 3, "compra": True, "pontuacao": 0.1},
        ]
        self.assertEqual(avaliar_capacidade(registros, 1), {
            "encontradas": 1, "perdidas": 1, "alertas": 0, "aleatorio": 2 / 3,
        })
        self.assertEqual(avaliar_capacidade(registros, 0)["perdidas"], 2)
        self.assertEqual(avaliar_capacidade(registros, 3)["encontradas"], 2)
        with self.assertRaises(ValueError):
            avaliar_capacidade(registros, 4)

    def test_diagnostico_sem_compras_ou_alertas(self):
        resultado = diagnosticar([{"compra": False, "pontuacao": 0.1}], 0.5)
        self.assertIsNone(resultado["Precisão"])
        self.assertIsNone(resultado["Revocação"])


class TesteInterface(unittest.TestCase):
    def abrir_app(self):
        app = AppTest.from_file(str(RAIZ / "app.py"), default_timeout=60).run()
        self.assertFalse(app.exception, app.exception)
        return app

    def test_historico_exibe_os_quatro_resultados(self):
        app = self.abrir_app()
        casos = {
            "Compra identificada": ("Compra", "Compra"),
            "Compra que o modelo deixou passar": ("Sem compra", "Compra"),
            "Alerta incorreto de compra": ("Compra", "Sem compra"),
            "Sessão sem compra identificada": ("Sem compra", "Sem compra"),
        }
        for caso, esperado in casos.items():
            with self.subTest(caso=caso):
                app.selectbox(key="caso_historico").select(caso).run()
                self.assertFalse(app.exception, app.exception)
                self.assertEqual(tuple(item.value for item in app.metric[1:]), esperado)

    def test_formulario_valido_aplica_limiar_do_pipeline(self):
        app = self.abrir_app()
        app.radio(key="modo").set_value("Simular sessão").run()
        app.number_input(key="ProductRelated").set_value(20)
        app.number_input(key="ProductRelated_Duration").set_value(600.0)
        app.button[0].click().run()
        self.assertFalse(app.exception or app.error)
        self.assertEqual(len(app.metric), 2)
        artefato = joblib.load(MODELO)
        sessao = pd.DataFrame([{
            "Administrative": 0, "Administrative_Duration": 0.0,
            "Informational": 0, "Informational_Duration": 0.0,
            "ProductRelated": 20, "ProductRelated_Duration": 600.0,
            "Month": app.selectbox[0].value, "VisitorType": app.selectbox[1].value,
            "Weekend": False,
        }])
        escore = artefato["pipeline"].predict_proba(sessao[ENTRADAS])[0, 1]
        self.assertEqual(app.metric[0].value, f"{escore:.4f}")
        self.assertEqual(app.metric[1].value, "Compra" if escore >= artefato["limiar"] else "Sem compra")

    def test_formulario_rejeita_contagem_e_duracao_negativas(self):
        app = self.abrir_app()
        app.radio(key="modo").set_value("Simular sessão").run()
        app.number_input(key="ProductRelated").set_value(-1)
        app.number_input(key="ProductRelated_Duration").set_value(-1.0)
        app.button[0].click().run()
        self.assertFalse(app.exception or app.metric)
        self.assertEqual(len(app.error), 1)
        self.assertIn("Páginas de produto", app.error[0].value)
        self.assertIn("Tempo em páginas de produto", app.error[0].value)

    def test_formulario_rejeita_duracao_positiva_com_zero_paginas(self):
        app = self.abrir_app()
        app.radio(key="modo").set_value("Simular sessão").run()
        app.number_input(key="ProductRelated_Duration").set_value(600.0)
        app.number_input(key="Informational_Duration").set_value(10.0)
        app.button[0].click().run()
        self.assertFalse(app.exception or app.metric)
        self.assertEqual(len(app.error), 1)
        self.assertIn("Tempo em páginas de produto", app.error[0].value)
        self.assertIn("Tempo em páginas informativas", app.error[0].value)

        app.number_input(key="ProductRelated").set_value(1)
        app.number_input(key="Informational_Duration").set_value(0.0)
        app.button[0].click().run()
        self.assertFalse(app.exception or app.error)
        self.assertEqual(len(app.metric), 2)

    def test_avaliacao_exibe_os_dois_graficos(self):
        app = self.abrir_app()
        app.radio(key="modo").set_value("Avaliação").run()
        self.assertFalse(app.exception, app.exception)
        self.assertEqual(len(app.get("imgs")), 2)

    def test_analise_atualiza_capacidade_e_exibe_tabelas(self):
        self.assertTrue(ARQUIVO_ANALISE.is_file(), "Gere a análise com python analise_validacao.py")
        app = self.abrir_app()
        app.radio(key="modo").set_value("Análise da validação").run()
        self.assertEqual(app.slider(key="capacidade").value, 50)
        for capacidade in (50, 100, 200):
            app.slider(key="capacidade").set_value(capacidade).run()
            self.assertFalse(app.exception, app.exception)
            metricas = {item.label: int(item.value) for item in app.metric[:3]}
            self.assertEqual(metricas["Compras encontradas"] + metricas["Alertas incorretos"], capacidade)
            self.assertEqual(metricas["Compras encontradas"] + metricas["Compras perdidas"], 1529)
        self.assertEqual(len(app.dataframe), 2)

    def test_modelo_ausente_exibe_instrucao(self):
        original = Path.is_file

        def arquivo_existe(caminho):
            return caminho != MODELO and original(caminho)

        with patch.object(Path, "is_file", arquivo_existe):
            app = self.abrir_app()
        self.assertIn("experimento.py", app.error[0].value)
        self.assertFalse(app.metric)

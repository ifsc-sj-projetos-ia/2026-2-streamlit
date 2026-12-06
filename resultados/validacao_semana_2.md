# Comparação inicial dos modelos

Validação cruzada de cinco dobras estratificadas e agrupadas em 9851 sessões.
Cada sessão recebe uma pontuação de um treino que não incluiu sua dobra.
A classe de compra representa 15.52% das sessões de desenvolvimento.

| Modelo | Average Precision | Limiar | Precisão | Revocação | F1 |
|---|---:|---:|---:|---:|---:|
| Dummy (classe mais frequente) | 0.1552 | 0.50 | 0.0000 | 0.0000 | 0.0000 |
| Regressão logística | 0.2857 | 0.25 | 0.3258 | 0.2832 | 0.3030 |
| Regressão logística | 0.2857 | 0.50 | 0.4598 | 0.0262 | 0.0495 |
| Regressão logística | 0.2857 | 0.75 | 0.4167 | 0.0033 | 0.0065 |

O Dummy prevê sempre a classe majoritária (sem compra) e tem revocação zero.
A precisão é registrada como zero quando o modelo não sinaliza nenhuma compra.
Os limiares são exploratórios. A seleção do limiar e a avaliação final ficam para a Semana 3.

![Curva de precisão e revocação](precisao_revocacao.png)

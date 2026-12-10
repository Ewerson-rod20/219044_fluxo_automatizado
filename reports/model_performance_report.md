# Relatório de desempenho — classificação de fibrilação atrial

## Resumo executivo

Este relatório avalia quatro classificadores para distinguir **PAF (fibrilação atrial paroxística)** de **NAF (ausência de fibrilação atrial)** no dataset [10,000 RR Interval Data](https://doi.org/10.6084/m9.figshare.28000112.v2). O arquivo original contém sequências de intervalos RR de gravações Holter de 24 horas. Para evitar vazamento entre batimentos correlacionados, a unidade analítica foi definida como uma gravação: cada arquivo foi resumido por estatísticas RR e dividido entre treino e teste como uma observação única.

Foram utilizados cinco ciclos com sementes distintas (101, 202, 303, 404, 505), holdout estratificado de 20% e validação cruzada `StratifiedKFold` de cinco folds. O melhor índice composto médio foi do modelo **SVC**. A métrica composta dá peso igual a balanced accuracy, F1, ROC-AUC e PR-AUC; como as classes são desbalanceadas (9.500 NAF e 500 PAF), PR-AUC e recall da classe PAF devem receber atenção especial.

## 1. Dados e preparação

- **Dataset:** 10,000 RR Interval Data (9500 NAF & 500 PAF)
- **Fonte:** [Figshare](https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112)
- **DOI:** [10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2)
- **Registros analíticos:** 10000
- **Classes:** NAF = 0 (9500), PAF = 1 (500)
- **Variáveis de entrada:** `rr_mean_ms`, `rr_std_ms`, `rr_min_ms`, `rr_q25_ms`, `rr_median_ms`, `rr_q75_ms`, `rr_max_ms`, `n_intervals`, `valid_fraction`, `noise_fraction`
- **Alvo:** `label`
- **Pré-processamento:** remoção do identificador `record_id`, agregação de sequências RR e exclusão de valores ausentes/inválidos

A tabela derivada contém estatísticas de posição e dispersão (`mean`, `std`, quartis, mínimo e máximo), contagem de intervalos válidos e frações de intervalos válidos/ruidosos. O rótulo foi preservado no nível da gravação, evitando que a divisão aleatória separe linhas do mesmo Holter em partições diferentes.

## 2. Modelos e protocolo

O modelo linear solicitado foi operacionalizado como **Regressão Logística**; KNN, SVC e Random Forest foram implementados como classificadores. Foram usadas ponderações de classe quando suportadas para reduzir o impacto do desbalanceamento. As métricas reportadas são accuracy, balanced accuracy, precisão, recall, F1, ROC-AUC e PR-AUC (average precision). Valores maiores são melhores em todas elas.

## 3. Resultados comparativos

**Tabela 1 — Média ± desvio-padrão entre as cinco repetições.**

| Modelo              | CV F1         | CV ROC-AUC    | CV PR-AUC     | Holdout F1    | Holdout ROC-AUC   | Holdout PR-AUC   |
|:--------------------|:--------------|:--------------|:--------------|:--------------|:------------------|:-----------------|
| Regressão Logística | 0.475 ± 0.007 | 0.954 ± 0.003 | 0.696 ± 0.012 | 0.475 ± 0.011 | 0.957 ± 0.012     | 0.711 ± 0.027    |
| KNN                 | 0.542 ± 0.005 | 0.873 ± 0.006 | 0.621 ± 0.016 | 0.580 ± 0.019 | 0.889 ± 0.007     | 0.648 ± 0.023    |
| SVC                 | 0.536 ± 0.016 | 0.953 ± 0.003 | 0.693 ± 0.014 | 0.556 ± 0.017 | 0.966 ± 0.005     | 0.751 ± 0.033    |
| Random Forest       | 0.609 ± 0.011 | 0.931 ± 0.005 | 0.661 ± 0.014 | 0.630 ± 0.020 | 0.954 ± 0.004     | 0.695 ± 0.023    |

![Figura 1 — Comparação das métricas de classificação.](figures/fig1_classification_comparison.png)

*Figura 1 — Desempenho médio e desvio-padrão nos conjuntos holdout. A PR-AUC é especialmente informativa para a classe PAF minoritária.*

## 4. Índice composto de performance

O índice foi calculado em cada repetição por normalização min–max entre os quatro modelos, sempre com orientação crescente, e depois pela média simples de quatro componentes: balanced accuracy, F1, ROC-AUC e PR-AUC. A escala 0–100 é relativa aos modelos comparados e não representa uma probabilidade de acerto.

**Tabela 2 — Índice composto e componentes médios.**

| Modelo              |   Índice médio |   DP |   Balanced accuracy |    F1 |   ROC-AUC |   PR-AUC |
|:--------------------|---------------:|-----:|--------------------:|------:|----------:|---------:|
| SVC                 |          87.15 | 4.99 |               97.28 | 52.35 |     98.96 |   100.00 |
| Random Forest       |          64.15 | 2.92 |               29.17 | 98.91 |     84.32 |    44.20 |
| Regressão Logística |          60.50 | 6.69 |               96.66 |  0.00 |     85.75 |    59.59 |
| KNN                 |          17.12 | 4.96 |                0.00 | 68.48 |      0.00 |     0.00 |

![Figura 2 — Distribuição do índice composto.](figures/fig2_composite_index.png)

*Figura 2 — Distribuição do índice composto nas cinco repetições; pontos pretos representam ciclos individuais.*

## 5. Testes estatísticos

Os cinco holdouts foram tratados como blocos pareados por semente. O teste global de Friedman foi aplicado às quatro métricas do índice. Comparações par a par usaram Wilcoxon pareado, com ajuste de Holm para múltiplas comparações. Pelo baixo número de repetições, os resultados são exploratórios e devem ser lidos junto com os tamanhos de efeito.

**Tabela 3 — Testes globais de Friedman.**

| Métrica           |   χ² Friedman |   p-valor |   n | Sig. (α=0,05)   |
|:------------------|--------------:|----------:|----:|:----------------|
| Balanced accuracy |       14.0400 |    0.0029 |   5 | True            |
| F1                |       12.1200 |    0.0070 |   5 | True            |
| ROC-AUC           |       12.1200 |    0.0070 |   5 | True            |
| PR-AUC            |       13.5600 |    0.0036 |   5 | True            |

**Tabela 4 — Wilcoxon pareado com correção de Holm.**

| Métrica           | Modelo A            | Modelo B      |      W |   p bruto |   p Holm |   r bisserial | Sig. (α=0,05)   |
|:------------------|:--------------------|:--------------|-------:|----------:|---------:|--------------:|:----------------|
| Balanced accuracy | Regressão Logística | KNN           | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |
| Balanced accuracy | Regressão Logística | SVC           | 5.0000 |    0.6250 |   0.6250 |       -0.3333 | False           |
| Balanced accuracy | Regressão Logística | Random Forest | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |
| Balanced accuracy | KNN                 | SVC           | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| Balanced accuracy | KNN                 | Random Forest | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| Balanced accuracy | SVC                 | Random Forest | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |
| F1                | Regressão Logística | KNN           | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| F1                | Regressão Logística | SVC           | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| F1                | Regressão Logística | Random Forest | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| F1                | KNN                 | SVC           | 3.0000 |    0.3125 |   0.3750 |        0.6000 | False           |
| F1                | KNN                 | Random Forest | 1.0000 |    0.1250 |   0.3750 |       -0.8667 | False           |
| F1                | SVC                 | Random Forest | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| ROC-AUC           | Regressão Logística | KNN           | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |
| ROC-AUC           | Regressão Logística | SVC           | 1.0000 |    0.1250 |   0.3750 |       -0.8667 | False           |
| ROC-AUC           | Regressão Logística | Random Forest | 6.0000 |    0.8125 |   0.8125 |        0.2000 | False           |
| ROC-AUC           | KNN                 | SVC           | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| ROC-AUC           | KNN                 | Random Forest | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| ROC-AUC           | SVC                 | Random Forest | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |
| PR-AUC            | Regressão Logística | KNN           | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |
| PR-AUC            | Regressão Logística | SVC           | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| PR-AUC            | Regressão Logística | Random Forest | 3.0000 |    0.3125 |   0.3750 |        0.6000 | False           |
| PR-AUC            | KNN                 | SVC           | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| PR-AUC            | KNN                 | Random Forest | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| PR-AUC            | SVC                 | Random Forest | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |

## 6. Matrizes de confusão

![Figura 3 — Matrizes de confusão agregadas.](figures/fig3_confusion_matrices.png)

*Figura 3 — Contagens agregadas dos cinco conjuntos holdout. A classe positiva é PAF (1).* 

## 7. Interpretação e limitações

O desempenho deve ser interpretado com cautela. O dataset apresenta forte desbalanceamento entre NAF e PAF, possíveis artefatos (`label = -1` no arquivo bruto), dependência temporal e múltiplos intervalos provenientes da mesma gravação. A agregação por gravação reduz o risco de leakage, mas também comprime a dinâmica do sinal e pode limitar a capacidade de detectar episódios curtos de PAF.

A origem clínica, a instituição de coleta e a população do estudo podem limitar a validade externa. A licença e o artigo associado devem ser consultados antes de qualquer redistribuição ou uso comercial. O download público não deve ser interpretado como autorização irrestrita para dados derivados ou aplicações clínicas. Nenhum resultado deste relatório deve ser usado como diagnóstico médico.

## 8. Reprodutibilidade

O preparador é `prepare_rr_dataset.py`; o leitor é `src/read_data.py`; a avaliação é `run_models.py`; e este documento é gerado por `generate_report.py`. O JSON completo está em `results/model_results.json`. Ambiente: Python `3.12.3 (main, Aug 31 2026, 10:18:26) [GCC 13.3.0]`, NumPy `2.5.4`, scikit-learn `1.9.1`. Resultados produzidos em `2026-12-10T11:12:26.441438+00:00`.

## Referências

1. [Dataset Figshare — 10,000 RR Interval Data](https://doi.org/10.6084/m9.figshare.28000112.v2).
2. [Zhang et al. (2025), Clinician-artificial intelligence collaboration](https://doi.org/10.1016/j.medj.2025.100668).
3. [Registro/API do dataset](https://api.figshare.com/v2/articles/28000112).

*Relatório gerado em 2026-12-10T11:12:30.747651+00:00.*

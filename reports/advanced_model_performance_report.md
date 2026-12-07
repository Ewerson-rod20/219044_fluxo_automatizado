# Relatório avançado de modelagem — fibrilação atrial

**Gerado em:** 2026-12-07T11:08:16.895487+00:00  
**Dataset:** 10,000 RR Interval Data (9500 NAF & 500 PAF)  
**Objetivo:** complementar o protocolo original com avaliação rigorosa para o projeto final da disciplina.

## Protocolo sem leakage

A divisão holdout estratificada de 20% foi feita antes do ajuste. Em cada repetição, o tuning ocorreu exclusivamente na partição de treino com `GridSearchCV` estratificado de 3 folds e seleção por PR-AUC. O holdout permaneceu intocado até a avaliação final. O procedimento foi repetido com as sementes [101, 202, 303, 404, 505].

## Modelos e métricas

Foram avaliados Regressão Logística, Random Forest, HistGradientBoosting e SVC com busca de hiperparâmetros. Quando instalados no ambiente, CatBoost e LightGBM são incluídos automaticamente. A métrica MCC foi adicionada por ser informativa em classes desbalanceadas. Também foram registradas balanced accuracy, precisão, recall, F1, ROC-AUC e PR-AUC.

**Tabela 1 — Média e desvio-padrão entre repetições.**

| Modelo                       |   balanced_accuracy_mean |   balanced_accuracy_std |   f1_mean |   f1_std |   mcc_mean |   mcc_std |   roc_auc_mean |   roc_auc_std |   average_precision_mean |   average_precision_std |   elapsed_seconds_mean |   elapsed_seconds_std |   peak_memory_mb_mean |   peak_memory_mb_std |
|:-----------------------------|-------------------------:|------------------------:|----------:|---------:|-----------:|----------:|---------------:|--------------:|-------------------------:|------------------------:|-----------------------:|----------------------:|----------------------:|---------------------:|
| catboost_tuned               |                   0.8815 |                  0.0189 |    0.6087 |   0.0314 |     0.6048 |    0.0280 |         0.9568 |        0.0061 |                   0.7510 |                  0.0186 |                 2.3029 |                0.2169 |                1.8986 |               0.0089 |
| hist_gradient_boosting_tuned |                   0.7775 |                  0.0095 |    0.6765 |   0.0226 |     0.6796 |    0.0262 |         0.9594 |        0.0056 |                   0.7499 |                  0.0255 |                 3.0756 |                0.2549 |                2.2003 |               0.0653 |
| lightgbm_tuned               |                   0.8473 |                  0.0041 |    0.6744 |   0.0132 |     0.6576 |    0.0135 |         0.9554 |        0.0102 |                   0.7637 |                  0.0207 |                16.4422 |               14.2654 |                2.0925 |               0.0213 |
| logistic_tuned               |                   0.9007 |                  0.0108 |    0.4773 |   0.0149 |     0.5056 |    0.0141 |         0.9566 |        0.0121 |                   0.7112 |                  0.0264 |                 1.7132 |                0.8293 |                1.9350 |               0.0727 |
| random_forest_tuned          |                   0.8094 |                  0.0266 |    0.6177 |   0.0200 |     0.6011 |    0.0257 |         0.9535 |        0.0025 |                   0.6974 |                  0.0220 |                13.8020 |                0.5687 |               20.5650 |               2.5544 |
| svc_tuned                    |                   0.9082 |                  0.0091 |    0.5702 |   0.0165 |     0.5822 |    0.0158 |         0.9703 |        0.0046 |                   0.7669 |                  0.0263 |                 9.0840 |                0.5897 |                1.9182 |               0.0023 |

## Foundation model tabular

O pipeline verifica a disponibilidade do TabPFN sem forçar download de pesos na execução diária. Estado observado: `pending_authorization`. Quando o pacote e os pesos forem disponibilizados no ambiente, a integração deve ser habilitada em uma execução controlada e documentada, mantendo o holdout separado.

## Interpretabilidade por permutação

A importância por permutação foi calculada no holdout para cada modelo concluído, com 10 repetições. As importâncias são associativas e não constituem evidência causal.

**Tabela 2 — Dez variáveis com maior importância média.**

| feature        |   importance_mean |
|:---------------|------------------:|
| rr_std_ms      |           0.47734 |
| rr_mean_ms     |           0.46162 |
| rr_q25_ms      |           0.27165 |
| rr_q75_ms      |           0.26060 |
| rr_median_ms   |           0.25925 |
| rr_max_ms      |           0.21513 |
| n_intervals    |           0.07154 |
| rr_min_ms      |           0.05463 |
| valid_fraction |           0.01244 |
| noise_fraction |           0.00672 |

## Análise de sensibilidade

Cada variável foi substituída individualmente pela mediana observada no treino, sem recalibrar o modelo. A queda em PR-AUC e F1 quantifica a sensibilidade operacional do modelo àquela variável.

**Tabela 3 — Maiores quedas médias após ablação individual.**

| feature        |   delta_average_precision |   delta_f1 |
|:---------------|--------------------------:|-----------:|
| rr_std_ms      |                   0.42273 |    0.29167 |
| rr_mean_ms     |                   0.37037 |    0.25126 |
| rr_q75_ms      |                   0.18358 |    0.13395 |
| rr_median_ms   |                   0.17937 |    0.19052 |
| rr_max_ms      |                   0.15474 |    0.09871 |
| rr_q25_ms      |                   0.11058 |    0.16058 |
| n_intervals    |                   0.03945 |    0.02216 |
| rr_min_ms      |                   0.00626 |    0.00543 |
| valid_fraction |                   0.00442 |    0.00841 |
| noise_fraction |                   0.00037 |    0.00684 |

## Custo computacional e reprodutibilidade

O JSON registra tempo de execução e pico de memória por modelo e repetição. O ambiente foi Python `3.12.3 (main, Aug 31 2026, 10:18:26) [GCC 13.3.0]`, NumPy `2.5.4` e scikit-learn `1.9.1`. Os arquivos auxiliares são `advanced_model_metrics.csv`, `permutation_importance.csv` e `sensitivity_analysis.csv`.

## Componentes não concluídos

- tabpfn: TabPFN requires one-time Prior Labs license acceptance; set ENABLE_TABPFN=1 only after authorization.
- tabpfn: TabPFN requires one-time Prior Labs license acceptance; set ENABLE_TABPFN=1 only after authorization.
- tabpfn: TabPFN requires one-time Prior Labs license acceptance; set ENABLE_TABPFN=1 only after authorization.
- tabpfn: TabPFN requires one-time Prior Labs license acceptance; set ENABLE_TABPFN=1 only after authorization.
- tabpfn: TabPFN requires one-time Prior Labs license acceptance; set ENABLE_TABPFN=1 only after authorization.

## Limitações

A base permanece fortemente desbalanceada e derivada de gravações Holter. A agregação reduz leakage entre batimentos, mas pode remover dinâmica temporal relevante. A avaliação é interna ao dataset e não substitui validação externa, calibração clínica ou análise por especialista. O TabPFN não deve ser considerado avaliado enquanto seu estado não for `completed` no JSON.

## Arquivos e referências

- Resultados completos: `results/advanced_model_results.json`.
- Métricas: `reports/advanced_model_metrics.csv`.
- Importância: `reports/permutation_importance.csv`.
- Sensibilidade: `reports/sensitivity_analysis.csv`.
- Dataset: [Figshare, DOI 10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2).

*Relatório gerado automaticamente em 2026-12-07T11:08:16.895506+00:00.*

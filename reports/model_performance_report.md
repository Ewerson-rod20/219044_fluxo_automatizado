# Relatório de desempenho preditivo dos modelos de regressão

## Resumo

Este relatório apresenta uma comparação reprodutível de quatro modelos para predição de **UCS (Mpa)**, a partir do arquivo `data/data.csv`. O experimento utilizou 5 repetições com sementes distintas (101, 202, 303, 404, 505), divisão holdout de 20% e validação cruzada em 5 folds embaralhados no conjunto de treinamento. Como o alvo é contínuo, o modelo originalmente denominado SVC foi operacionalizado como **SVR**, a variante de regressão do SVM.

O melhor desempenho médio no holdout segundo o índice composto foi do modelo **SVR**. Esse índice combina, com pesos iguais, R², RMSE e MAPE após normalização relativa entre os modelos em cada repetição. O índice é uma medida comparativa — não substitui a interpretação das métricas originais.

## 1. Dados e desenho experimental

- **Fonte dos resultados:** `results/model_results.json`
- **Tarefa:** regressão supervisionada
- **Variável resposta:** `UCS (Mpa)`
- **Preditores:** `Nano-silica (% BWOC)`, `Nano-alumina (% BWOC)`, `Nano-titanium dioxide (% BWOC)`, `Density (g/cm3)`, `Temperature (°C)`
- **Validação:** KFold com 5 folds, embaralhamento ativado e 5 repetições independentes
- **Avaliação externa:** conjunto holdout de 20% em cada repetição
- **Métricas:** R² (maior é melhor), RMSE e MAPE (menores são melhores)
- **Nível de significância:** α = 0,05

Os testes inferenciais foram calculados sobre os cinco resultados holdout pareados por semente. Essa escolha evita inflar artificialmente o tamanho amostral tratando os folds internos como observações independentes. Devido ao número reduzido de repetições, os p-valores devem ser interpretados como evidência exploratória, acompanhados dos tamanhos de efeito.

## 2. Desempenho quantitativo

A Tabela 1 apresenta média ± desvio-padrão entre as cinco repetições. As métricas de CV representam a média dos cinco folds dentro de cada repetição; as métricas holdout representam a avaliação no conjunto não utilizado no ajuste final daquela repetição.

**Tabela 1 — Desempenho dos modelos (média ± DP).**

| Modelo           | CV R²         | CV RMSE       | CV MAPE (%)   | Holdout R²    | Holdout RMSE   | Holdout MAPE (%)   |
|:-----------------|:--------------|:--------------|:--------------|:--------------|:---------------|:-------------------|
| Regressão Linear | 0.742 ± 0.016 | 1.766 ± 0.035 | 5.15 ± 0.09   | 0.696 ± 0.093 | 1.882 ± 0.156  | 5.28 ± 0.46        |
| KNN              | 0.725 ± 0.038 | 1.815 ± 0.120 | 5.24 ± 0.37   | 0.674 ± 0.146 | 1.927 ± 0.216  | 5.25 ± 0.55        |
| SVR              | 0.739 ± 0.031 | 1.771 ± 0.095 | 5.04 ± 0.28   | 0.725 ± 0.108 | 1.776 ± 0.193  | 4.82 ± 0.49        |
| Random Forest    | 0.736 ± 0.022 | 1.781 ± 0.076 | 5.15 ± 0.15   | 0.653 ± 0.113 | 2.009 ± 0.144  | 5.53 ± 0.28        |

![Figura 1 — Comparação das métricas no holdout.](figures/fig1_holdout_comparison.png)

*Figura 1 — Médias e desvios-padrão das métricas no holdout. Para R², valores maiores indicam melhor desempenho; para RMSE e MAPE, valores menores são preferíveis.*

## 3. Índice composto de performance

Para permitir uma ordenação única, cada métrica holdout foi convertida em uma pontuação de 0 a 100 dentro de cada repetição. Para R² foi usada normalização crescente; para RMSE e MAPE, normalização decrescente. O índice final é a média simples das três pontuações, com pesos de 1/3 para cada métrica.

**Tabela 2 — Índice composto de desempenho.**

| Modelo           |   Índice composto médio |    DP |   Componente R² |   Componente RMSE |   Componente MAPE |
|:-----------------|------------------------:|------:|----------------:|------------------:|------------------:|
| SVR              |                   98.24 |  3.93 |           97.46 |             97.27 |            100.00 |
| Regressão Linear |                   50.54 | 32.50 |           55.71 |             54.60 |             41.31 |
| KNN              |                   45.50 | 40.43 |           42.54 |             41.72 |             52.22 |
| Random Forest    |                    9.25 | 18.39 |            7.53 |              7.16 |             13.06 |

![Figura 2 — Distribuição do índice composto.](figures/fig2_composite_index.png)

*Figura 2 — Distribuição do índice composto nas cinco repetições. Os pontos representam as repetições individuais.*

## 4. Comparação estatística

### 4.1 Teste global de Friedman

O teste de Friedman foi aplicado separadamente para R², RMSE e MAPE, considerando os modelos como tratamentos relacionados e as repetições como blocos. A hipótese nula é de que os modelos possuem o mesmo desempenho mediano.

| Métrica   |   χ² de Friedman |   p-valor |   n | Sig. (α=0,05)   |
|:----------|-----------------:|----------:|----:|:----------------|
| R²        |          10.6800 |    0.0136 |   5 | True            |
| RMSE      |          10.6800 |    0.0136 |   5 | True            |
| MAPE (%)  |          10.6800 |    0.0136 |   5 | True            |

### 4.2 Comparações par a par

Após o teste global, foram realizadas comparações pareadas de Wilcoxon entre todos os pares de modelos. Os p-valores foram ajustados pelo procedimento de Holm dentro de cada métrica. O tamanho de efeito reportado é o rank-biserial, em que valores positivos favorecem o Modelo A conforme a diferença `A − B` da métrica; a interpretação deve considerar a direção desejável de cada métrica.

| metric   | Modelo A         | Modelo B      |      W |   p bruto |   p Holm |   r bisserial | Sig. (α=0,05)   |
|:---------|:-----------------|:--------------|-------:|----------:|---------:|--------------:|:----------------|
| R²       | Regressão Linear | KNN           | 7.0000 |    1.0000 |   1.0000 |        0.0667 | False           |
| R²       | Regressão Linear | SVR           | 2.0000 |    0.1875 |   0.5625 |       -0.7333 | False           |
| R²       | Regressão Linear | Random Forest | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |
| R²       | KNN              | SVR           | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| R²       | KNN              | Random Forest | 4.0000 |    0.4375 |   0.8750 |        0.4667 | False           |
| R²       | SVR              | Random Forest | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |
| RMSE     | Regressão Linear | KNN           | 6.0000 |    0.8125 |   0.8125 |       -0.2000 | False           |
| RMSE     | Regressão Linear | SVR           | 1.0000 |    0.1250 |   0.3750 |        0.8667 | False           |
| RMSE     | Regressão Linear | Random Forest | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| RMSE     | KNN              | SVR           | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |
| RMSE     | KNN              | Random Forest | 3.0000 |    0.3125 |   0.6250 |       -0.6000 | False           |
| RMSE     | SVR              | Random Forest | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |
| MAPE (%) | Regressão Linear | KNN           | 7.0000 |    1.0000 |   1.0000 |        0.0667 | False           |
| MAPE (%) | Regressão Linear | SVR           | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |
| MAPE (%) | Regressão Linear | Random Forest | 1.0000 |    0.1250 |   0.3750 |       -0.8667 | False           |
| MAPE (%) | KNN              | SVR           | 0.0000 |    0.0625 |   0.3750 |        1.0000 | False           |
| MAPE (%) | KNN              | Random Forest | 2.0000 |    0.1875 |   0.3750 |       -0.7333 | False           |
| MAPE (%) | SVR              | Random Forest | 0.0000 |    0.0625 |   0.3750 |       -1.0000 | False           |

Foram identificadas **0 comparações pareadas significativas** após a correção de Holm, considerando α = 0,05. Resultados não significativos não demonstram equivalência; indicam apenas que a evidência disponível não foi suficiente para rejeitar a hipótese nula nas cinco repetições.

## 5. Valores observados e preditos

![Figura 3 — Valores observados versus preditos.](figures/fig3_observed_vs_predicted.png)

*Figura 3 — Relação entre valores observados e preditos no holdout. A linha tracejada representa a concordância perfeita (`y = x`). As cores indicam a repetição experimental.*

## 6. Discussão

O índice composto favoreceu **SVR**, mas a escolha do modelo deve considerar também a métrica associada ao objetivo científico. R² quantifica a proporção de variância explicada, RMSE penaliza mais fortemente erros absolutos grandes e MAPE expressa o erro relativo médio em percentual. Portanto, modelos com índices compostos próximos podem ter perfis de erro distintos.

Os testes estatísticos foram conduzidos em amostras pequenas (`n = 5` repetições). Recomenda-se ampliar o número de repetições, definir previamente a métrica primária e, se possível, utilizar validação externa adicional antes de uma conclusão confirmatória. A comparação também deve ser refeita caso sejam alterados o pré-processamento, os hiperparâmetros ou a composição do conjunto de dados.

## 7. Reprodutibilidade

O relatório foi gerado automaticamente por `generate_report.py` a partir do JSON de resultados. Ambiente registrado no experimento: Python `3.12.3 (main, Aug 31 2026, 10:18:26) [GCC 13.3.0]`, NumPy `2.5.4` e scikit-learn `1.9.1`. Data de geração dos resultados: `2026-11-27T14:14:42.363658+00:00`.

---

*Relatório gerado em 2026-11-27T14:26:50.686235+00:00 — documento preparado para análise técnica e incorporação em manuscrito científico.*

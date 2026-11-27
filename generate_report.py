#!/usr/bin/env python3
"""Gera um relatório de desempenho de modelos a partir de model_results.json.

O relatório é voltado para uso em artigo: inclui metodologia, tabelas,
figuras, comparação estatística pareada e um índice composto de desempenho.
"""

from __future__ import annotations

import argparse
import json
import math
import platform
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import friedmanchisquare, wilcoxon


MODEL_LABELS = {
    "linear": "Regressão Linear",
    "knn": "KNN",
    "svc": "SVR",
    "random_forest": "Random Forest",
}
MODEL_ORDER = ["linear", "knn", "svc", "random_forest"]
METRIC_LABELS = {
    "r2": "R²",
    "rmse": "RMSE",
    "mape_percent": "MAPE (%)",
}
METRIC_DIRECTIONS = {"r2": "max", "rmse": "min", "mape_percent": "min"}


def load_results(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def extract_frames(results: dict[str, Any]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rows = []
    prediction_rows = []
    for repetition in results["repetitions"]:
        rep_id = repetition["repetition"]
        seed = repetition["seed"]
        for model, data in repetition["models"].items():
            cv_summary = data["cv_5_fold"]["summary"]
            holdout = data["holdout_test"]
            row = {"repetition": rep_id, "seed": seed, "model": model}
            for metric in METRIC_LABELS:
                row[f"cv_{metric}"] = cv_summary[metric]["mean"]
                row[f"holdout_{metric}"] = holdout["metrics"][metric]
            rows.append(row)
            for actual, predicted in zip(holdout["actual"], holdout["predictions"]):
                prediction_rows.append({
                    "repetition": rep_id,
                    "seed": seed,
                    "model": model,
                    "actual": actual,
                    "predicted": predicted,
                })
    detail = pd.DataFrame(rows)
    predictions = pd.DataFrame(prediction_rows)
    summary_rows = []
    for model in MODEL_ORDER:
        subset = detail[detail.model == model]
        row = {"model": model}
        for split in ("cv", "holdout"):
            for metric in METRIC_LABELS:
                values = subset[f"{split}_{metric}"]
                row[f"{split}_{metric}_mean"] = values.mean()
                row[f"{split}_{metric}_std"] = values.std(ddof=1)
        summary_rows.append(row)
    summary = pd.DataFrame(summary_rows)
    return detail, summary, predictions


def holm_adjust(p_values: list[float]) -> list[float]:
    """Ajuste de Holm-Bonferroni para uma família de testes."""
    order = np.argsort(p_values)
    adjusted = np.empty(len(p_values), dtype=float)
    running = 0.0
    for rank, index in enumerate(order):
        value = min(1.0, (len(p_values) - rank) * p_values[index])
        running = max(running, value)
        adjusted[index] = running
    return adjusted.tolist()


def rank_biserial(x: np.ndarray, y: np.ndarray) -> float:
    differences = np.asarray(x) - np.asarray(y)
    nonzero = differences[differences != 0]
    if len(nonzero) == 0:
        return 0.0
    ranks = pd.Series(np.abs(nonzero)).rank(method="average").to_numpy()
    w_plus = ranks[nonzero > 0].sum()
    w_minus = ranks[nonzero < 0].sum()
    denominator = len(nonzero) * (len(nonzero) + 1) / 2
    return float((w_plus - w_minus) / denominator) if denominator else 0.0


def statistical_tests(detail: pd.DataFrame, split: str = "holdout") -> tuple[pd.DataFrame, pd.DataFrame]:
    omnibus_rows = []
    pairwise_rows = []
    for metric in METRIC_LABELS:
        values = [detail[detail.model == model][f"{split}_{metric}"].to_numpy() for model in MODEL_ORDER]
        statistic, p_value = friedmanchisquare(*values)
        omnibus_rows.append({
            "split": split,
            "metric": metric,
            "test": "Friedman",
            "statistic": float(statistic),
            "p_value": float(p_value),
            "significant_0_05": bool(p_value < 0.05),
            "n_repetitions": len(values[0]),
        })
        raw_p = []
        pair_info = []
        for model_a, model_b in combinations(MODEL_ORDER, 2):
            x = detail[detail.model == model_a][f"{split}_{metric}"].to_numpy()
            y = detail[detail.model == model_b][f"{split}_{metric}"].to_numpy()
            try:
                test = wilcoxon(x, y, alternative="two-sided", method="auto")
                statistic, p_value = float(test.statistic), float(test.pvalue)
            except ValueError:
                statistic, p_value = 0.0, 1.0
            pair_info.append({
                "split": split,
                "metric": metric,
                "model_a": model_a,
                "model_b": model_b,
                "statistic": statistic,
                "p_value": p_value,
                "effect_rank_biserial": rank_biserial(x, y),
                "direction": "A > B" if np.mean(x) > np.mean(y) else "A < B",
            })
            raw_p.append(p_value)
        for item, adjusted in zip(pair_info, holm_adjust(raw_p)):
            item["p_value_holm"] = adjusted
            item["significant_0_05"] = bool(adjusted < 0.05)
            pairwise_rows.append(item)
    return pd.DataFrame(omnibus_rows), pd.DataFrame(pairwise_rows)


def composite_index(detail: pd.DataFrame, split: str = "holdout") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Calcula o índice 0-100 por repetição, normalizando cada métrica entre modelos."""
    rows = []
    for repetition in sorted(detail.repetition.unique()):
        block = detail[detail.repetition == repetition].copy()
        components = {}
        for metric, direction in METRIC_DIRECTIONS.items():
            column = f"{split}_{metric}"
            values = block[column].to_numpy(dtype=float)
            low, high = values.min(), values.max()
            if math.isclose(low, high):
                score = np.full(len(values), 100.0)
            elif direction == "max":
                score = (values - low) / (high - low) * 100
            else:
                score = (high - values) / (high - low) * 100
            components[metric] = score
        for index, model in enumerate(block.model):
            rows.append({
                "repetition": repetition,
                "model": model,
                "r2_score": components["r2"][index],
                "rmse_score": components["rmse"][index],
                "mape_score": components["mape_percent"][index],
                "composite_score": np.mean([components["r2"][index], components["rmse"][index], components["mape_percent"][index]]),
            })
    scores = pd.DataFrame(rows)
    summary = scores.groupby("model", as_index=False).agg(
        composite_mean=("composite_score", "mean"),
        composite_std=("composite_score", "std"),
        r2_component_mean=("r2_score", "mean"),
        rmse_component_mean=("rmse_score", "mean"),
        mape_component_mean=("mape_score", "mean"),
    ).sort_values("composite_mean", ascending=False)
    return scores, summary


def fmt(value: float, digits: int = 3) -> str:
    return "—" if pd.isna(value) else f"{value:.{digits}f}"


def summary_table(summary: pd.DataFrame) -> str:
    rows = []
    for _, row in summary.iterrows():
        rows.append({
            "Modelo": MODEL_LABELS[row.model],
            "CV R²": f"{fmt(row.cv_r2_mean)} ± {fmt(row.cv_r2_std)}",
            "CV RMSE": f"{fmt(row.cv_rmse_mean)} ± {fmt(row.cv_rmse_std)}",
            "CV MAPE (%)": f"{fmt(row.cv_mape_percent_mean, 2)} ± {fmt(row.cv_mape_percent_std, 2)}",
            "Holdout R²": f"{fmt(row.holdout_r2_mean)} ± {fmt(row.holdout_r2_std)}",
            "Holdout RMSE": f"{fmt(row.holdout_rmse_mean)} ± {fmt(row.holdout_rmse_std)}",
            "Holdout MAPE (%)": f"{fmt(row.holdout_mape_percent_mean, 2)} ± {fmt(row.holdout_mape_percent_std, 2)}",
        })
    return pd.DataFrame(rows).to_markdown(index=False)


def make_figures(detail: pd.DataFrame, predictions: pd.DataFrame, scores: pd.DataFrame, figure_dir: Path) -> list[str]:
    figure_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="talk", font_scale=0.82)
    palette = {model: color for model, color in zip(MODEL_ORDER, ["#1f4e79", "#d97706", "#2a9d8f", "#8b1e3f"])}

    fig, axes = plt.subplots(1, 3, figsize=(17, 5.4), constrained_layout=True)
    for ax, metric in zip(axes, METRIC_LABELS):
        column = f"holdout_{metric}"
        sns.barplot(data=detail, x="model", y=column, hue="model", order=MODEL_ORDER, hue_order=MODEL_ORDER, estimator="mean", errorbar="sd", palette=palette, legend=False, ax=ax)
        ax.set_title(METRIC_LABELS[metric], fontweight="bold")
        ax.set_xlabel("")
        ax.set_ylabel("Valor médio ± DP")
        ax.set_xticks(range(len(MODEL_ORDER)), [MODEL_LABELS[m].replace("Regressão ", "") for m in MODEL_ORDER], rotation=25, ha="right")
    fig.suptitle("Desempenho no conjunto holdout", fontweight="bold", y=1.04)
    fig.savefig(figure_dir / "fig1_holdout_comparison.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 6.5))
    sns.boxplot(data=scores, x="model", y="composite_score", hue="model", order=MODEL_ORDER, hue_order=MODEL_ORDER, palette=palette, legend=False, ax=ax, width=0.55)
    sns.stripplot(data=scores, x="model", y="composite_score", order=MODEL_ORDER, color="#222222", size=6, jitter=0.12, ax=ax)
    ax.set_title("Distribuição do índice composto por repetição", fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("Índice composto (0–100)")
    ax.set_xticks(range(len(MODEL_ORDER)), [MODEL_LABELS[m] for m in MODEL_ORDER], rotation=20, ha="right")
    fig.savefig(figure_dir / "fig2_composite_index.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(12, 11), constrained_layout=True)
    for ax, model in zip(axes.flat, MODEL_ORDER):
        subset = predictions[predictions.model == model]
        sns.scatterplot(data=subset, x="actual", y="predicted", hue="repetition", palette="viridis", s=45, alpha=0.78, ax=ax, legend=False)
        limits = [min(subset.actual.min(), subset.predicted.min()), max(subset.actual.max(), subset.predicted.max())]
        ax.plot(limits, limits, linestyle="--", color="#333333", linewidth=1.2)
        ax.set_title(MODEL_LABELS[model], fontweight="bold")
        ax.set_xlabel("Valor observado (UCS)")
        ax.set_ylabel("Valor predito (UCS)")
    fig.suptitle("Valores observados versus preditos no holdout", fontweight="bold", y=1.02)
    fig.savefig(figure_dir / "fig3_observed_vs_predicted.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    return ["figures/fig1_holdout_comparison.png", "figures/fig2_composite_index.png", "figures/fig3_observed_vs_predicted.png"]


def tests_table(frame: pd.DataFrame, pairwise: bool = False) -> str:
    if frame.empty:
        return "Nenhum teste disponível."
    display = frame.copy()
    display["metric"] = display["metric"].map(METRIC_LABELS)
    if pairwise:
        display["model_a"] = display["model_a"].map(MODEL_LABELS)
        display["model_b"] = display["model_b"].map(MODEL_LABELS)
        display = display.rename(columns={"model_a": "Modelo A", "model_b": "Modelo B", "statistic": "W", "p_value": "p bruto", "p_value_holm": "p Holm", "effect_rank_biserial": "r bisserial", "significant_0_05": "Sig. (α=0,05)"})
        display = display[["metric", "Modelo A", "Modelo B", "W", "p bruto", "p Holm", "r bisserial", "Sig. (α=0,05)"]]
    else:
        display = display.rename(columns={"metric": "Métrica", "statistic": "χ² de Friedman", "p_value": "p-valor", "significant_0_05": "Sig. (α=0,05)", "n_repetitions": "n"})
        display = display[["Métrica", "χ² de Friedman", "p-valor", "n", "Sig. (α=0,05)"]]
    return display.to_markdown(index=False, floatfmt=".4f")


def create_report(results: dict[str, Any], input_path: Path, output_path: Path) -> None:
    detail, summary, predictions = extract_frames(results)
    omnibus, pairwise = statistical_tests(detail, split="holdout")
    scores, composite = composite_index(detail, split="holdout")
    figure_paths = make_figures(detail, predictions, scores, output_path.parent / "figures")
    best_model = composite.iloc[0].model
    meta = results["metadata"]
    significance_count = int(pairwise["significant_0_05"].sum())

    composite_display = composite.rename(columns={
        "model": "Modelo", "composite_mean": "Índice composto médio", "composite_std": "DP",
        "r2_component_mean": "Componente R²", "rmse_component_mean": "Componente RMSE", "mape_component_mean": "Componente MAPE",
    }).copy()
    composite_display["Modelo"] = composite_display["Modelo"].map(MODEL_LABELS)
    composite_display = composite_display[["Modelo", "Índice composto médio", "DP", "Componente R²", "Componente RMSE", "Componente MAPE"]]

    report = f"""# Relatório de desempenho preditivo dos modelos de regressão

## Resumo

Este relatório apresenta uma comparação reprodutível de quatro modelos para predição de **{meta['target']}**, a partir do arquivo `{meta['data_path']}`. O experimento utilizou {meta['n_repetitions']} repetições com sementes distintas ({', '.join(map(str, meta['seeds']))}), divisão holdout de 20% e validação cruzada em 5 folds embaralhados no conjunto de treinamento. Como o alvo é contínuo, o modelo originalmente denominado SVC foi operacionalizado como **SVR**, a variante de regressão do SVM.

O melhor desempenho médio no holdout segundo o índice composto foi do modelo **{MODEL_LABELS[best_model]}**. Esse índice combina, com pesos iguais, R², RMSE e MAPE após normalização relativa entre os modelos em cada repetição. O índice é uma medida comparativa — não substitui a interpretação das métricas originais.

## 1. Dados e desenho experimental

- **Fonte dos resultados:** `{input_path}`
- **Tarefa:** regressão supervisionada
- **Variável resposta:** `{meta['target']}`
- **Preditores:** {', '.join(f'`{x}`' for x in meta['features'])}
- **Validação:** KFold com 5 folds, embaralhamento ativado e 5 repetições independentes
- **Avaliação externa:** conjunto holdout de 20% em cada repetição
- **Métricas:** R² (maior é melhor), RMSE e MAPE (menores são melhores)
- **Nível de significância:** α = 0,05

Os testes inferenciais foram calculados sobre os cinco resultados holdout pareados por semente. Essa escolha evita inflar artificialmente o tamanho amostral tratando os folds internos como observações independentes. Devido ao número reduzido de repetições, os p-valores devem ser interpretados como evidência exploratória, acompanhados dos tamanhos de efeito.

## 2. Desempenho quantitativo

A Tabela 1 apresenta média ± desvio-padrão entre as cinco repetições. As métricas de CV representam a média dos cinco folds dentro de cada repetição; as métricas holdout representam a avaliação no conjunto não utilizado no ajuste final daquela repetição.

**Tabela 1 — Desempenho dos modelos (média ± DP).**

{summary_table(summary)}

![Figura 1 — Comparação das métricas no holdout.]({figure_paths[0]})

*Figura 1 — Médias e desvios-padrão das métricas no holdout. Para R², valores maiores indicam melhor desempenho; para RMSE e MAPE, valores menores são preferíveis.*

## 3. Índice composto de performance

Para permitir uma ordenação única, cada métrica holdout foi convertida em uma pontuação de 0 a 100 dentro de cada repetição. Para R² foi usada normalização crescente; para RMSE e MAPE, normalização decrescente. O índice final é a média simples das três pontuações, com pesos de 1/3 para cada métrica.

**Tabela 2 — Índice composto de desempenho.**

{composite_display.to_markdown(index=False, floatfmt='.2f')}

![Figura 2 — Distribuição do índice composto.]({figure_paths[1]})

*Figura 2 — Distribuição do índice composto nas cinco repetições. Os pontos representam as repetições individuais.*

## 4. Comparação estatística

### 4.1 Teste global de Friedman

O teste de Friedman foi aplicado separadamente para R², RMSE e MAPE, considerando os modelos como tratamentos relacionados e as repetições como blocos. A hipótese nula é de que os modelos possuem o mesmo desempenho mediano.

{tests_table(omnibus)}

### 4.2 Comparações par a par

Após o teste global, foram realizadas comparações pareadas de Wilcoxon entre todos os pares de modelos. Os p-valores foram ajustados pelo procedimento de Holm dentro de cada métrica. O tamanho de efeito reportado é o rank-biserial, em que valores positivos favorecem o Modelo A conforme a diferença `A − B` da métrica; a interpretação deve considerar a direção desejável de cada métrica.

{tests_table(pairwise, pairwise=True)}

Foram identificadas **{significance_count} comparações pareadas significativas** após a correção de Holm, considerando α = 0,05. Resultados não significativos não demonstram equivalência; indicam apenas que a evidência disponível não foi suficiente para rejeitar a hipótese nula nas cinco repetições.

## 5. Valores observados e preditos

![Figura 3 — Valores observados versus preditos.]({figure_paths[2]})

*Figura 3 — Relação entre valores observados e preditos no holdout. A linha tracejada representa a concordância perfeita (`y = x`). As cores indicam a repetição experimental.*

## 6. Discussão

O índice composto favoreceu **{MODEL_LABELS[best_model]}**, mas a escolha do modelo deve considerar também a métrica associada ao objetivo científico. R² quantifica a proporção de variância explicada, RMSE penaliza mais fortemente erros absolutos grandes e MAPE expressa o erro relativo médio em percentual. Portanto, modelos com índices compostos próximos podem ter perfis de erro distintos.

Os testes estatísticos foram conduzidos em amostras pequenas (`n = {meta['n_repetitions']}` repetições). Recomenda-se ampliar o número de repetições, definir previamente a métrica primária e, se possível, utilizar validação externa adicional antes de uma conclusão confirmatória. A comparação também deve ser refeita caso sejam alterados o pré-processamento, os hiperparâmetros ou a composição do conjunto de dados.

## 7. Reprodutibilidade

O relatório foi gerado automaticamente por `generate_report.py` a partir do JSON de resultados. Ambiente registrado no experimento: Python `{meta.get('python', 'não informado')}`, NumPy `{meta.get('numpy', 'não informado')}` e scikit-learn `{meta.get('scikit_learn', 'não informado')}`. Data de geração dos resultados: `{meta.get('generated_at_utc', 'não informado')}`.

---

*Relatório gerado em {datetime.now(timezone.utc).isoformat()} — documento preparado para análise técnica e incorporação em manuscrito científico.*
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    composite.to_csv(output_path.parent / "composite_scores_by_repetition.csv", index=False)
    omnibus.to_csv(output_path.parent / "friedman_tests.csv", index=False)
    pairwise.to_csv(output_path.parent / "wilcoxon_pairwise_tests.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="results/model_results.json", help="JSON de resultados")
    parser.add_argument("--output", default="reports/model_performance_report.md", help="Markdown de saída")
    args = parser.parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)
    results = load_results(input_path)
    create_report(results, input_path, output_path)
    print(f"Relatório salvo em: {output_path}")
    print(f"Figuras salvas em: {output_path.parent / 'figures'}")
    print(f"Tabelas estatísticas salvas em: {output_path.parent}")


if __name__ == "__main__":
    main()

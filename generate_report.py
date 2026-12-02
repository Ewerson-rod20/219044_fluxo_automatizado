#!/usr/bin/env python3
"""Gera relatório Markdown profissional a partir de model_results.json de classificação."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import friedmanchisquare, wilcoxon

MODEL_LABELS = {"linear": "Regressão Logística", "knn": "KNN", "svc": "SVC", "random_forest": "Random Forest"}
MODEL_ORDER = ["linear", "knn", "svc", "random_forest"]
REPORT_METRICS = ["accuracy", "balanced_accuracy", "precision", "recall", "f1", "roc_auc", "average_precision"]
COMPOSITE_METRICS = ["balanced_accuracy", "f1", "roc_auc", "average_precision"]
METRIC_LABELS = {"accuracy": "Accuracy", "balanced_accuracy": "Balanced accuracy", "precision": "Precisão", "recall": "Recall", "f1": "F1", "roc_auc": "ROC-AUC", "average_precision": "PR-AUC"}


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def extract(results: dict[str, Any]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rows, prediction_rows = [], []
    for rep in results["repetitions"]:
        for model, data in rep["models"].items():
            row = {"repetition": rep["repetition"], "seed": rep["seed"], "model": model}
            for metric in REPORT_METRICS:
                row[f"cv_{metric}"] = data["cv_5_fold"]["summary"][metric]["mean"]
                row[f"holdout_{metric}"] = data["holdout_test"]["metrics"][metric]
            rows.append(row)
            holdout = data["holdout_test"]
            for actual, predicted, score in zip(holdout["actual"], holdout["predictions"], holdout["positive_scores"]):
                prediction_rows.append({"repetition": rep["repetition"], "model": model, "actual": actual, "predicted": predicted, "score": score})
    detail = pd.DataFrame(rows)
    predictions = pd.DataFrame(prediction_rows)
    summary_rows = []
    for model in MODEL_ORDER:
        subset = detail[detail.model == model]
        row = {"model": model}
        for split in ["cv", "holdout"]:
            for metric in REPORT_METRICS:
                values = subset[f"{split}_{metric}"]
                row[f"{split}_{metric}_mean"] = values.mean()
                row[f"{split}_{metric}_std"] = values.std(ddof=1)
        summary_rows.append(row)
    return detail, pd.DataFrame(summary_rows), predictions


def holm(pvalues: list[float]) -> list[float]:
    order = np.argsort(pvalues)
    out = np.empty(len(pvalues))
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[index]))
        out[index] = running
    return out.tolist()


def rank_biserial(x: np.ndarray, y: np.ndarray) -> float:
    d = x - y
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    ranks = pd.Series(np.abs(d)).rank(method="average").to_numpy()
    denom = len(d) * (len(d) + 1) / 2
    return float((ranks[d > 0].sum() - ranks[d < 0].sum()) / denom)


def tests(detail: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    global_rows, pair_rows = [], []
    for metric in COMPOSITE_METRICS:
        arrays = [detail[detail.model == model][f"holdout_{metric}"].to_numpy() for model in MODEL_ORDER]
        statistic, p = friedmanchisquare(*arrays)
        global_rows.append({"metric": metric, "statistic": float(statistic), "p_value": float(p), "n_repetitions": len(arrays[0]), "significant": bool(p < 0.05)})
        raw, items = [], []
        for model_a, model_b in combinations(MODEL_ORDER, 2):
            x = detail[detail.model == model_a][f"holdout_{metric}"].to_numpy()
            y = detail[detail.model == model_b][f"holdout_{metric}"].to_numpy()
            try:
                result = wilcoxon(x, y, alternative="two-sided", method="auto")
                stat, pvalue = float(result.statistic), float(result.pvalue)
            except ValueError:
                stat, pvalue = 0.0, 1.0
            raw.append(pvalue)
            items.append({"metric": metric, "model_a": model_a, "model_b": model_b, "statistic": stat, "p_value": pvalue, "effect": rank_biserial(x, y)})
        for item, adjusted in zip(items, holm(raw)):
            item["p_holm"] = adjusted
            item["significant"] = bool(adjusted < 0.05)
            pair_rows.append(item)
    return pd.DataFrame(global_rows), pd.DataFrame(pair_rows)


def composite(detail: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    for repetition in sorted(detail.repetition.unique()):
        block = detail[detail.repetition == repetition].copy()
        scores = {}
        for metric in COMPOSITE_METRICS:
            values = block[f"holdout_{metric}"].to_numpy(float)
            low, high = values.min(), values.max()
            scores[metric] = np.full(len(values), 100.0) if high == low else (values - low) / (high - low) * 100
        for index, model in enumerate(block.model):
            rows.append({"repetition": repetition, "model": model, **{f"{metric}_score": scores[metric][index] for metric in COMPOSITE_METRICS}, "composite_score": np.mean([scores[m][index] for m in COMPOSITE_METRICS])})
    values = pd.DataFrame(rows)
    summary = values.groupby("model", as_index=False).agg(composite_mean=("composite_score", "mean"), composite_std=("composite_score", "std"), **{f"{m}_mean": (f"{m}_score", "mean") for m in COMPOSITE_METRICS}).sort_values("composite_mean", ascending=False)
    return values, summary


def figure_paths(detail: pd.DataFrame, predictions: pd.DataFrame, scores: pd.DataFrame, directory: Path) -> list[str]:
    directory.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="talk", font_scale=0.8)
    palette = dict(zip(MODEL_ORDER, ["#1f4e79", "#d97706", "#2a9d8f", "#8b1e3f"]))
    fig, axes = plt.subplots(1, 4, figsize=(19, 5.4), constrained_layout=True)
    for ax, metric in zip(axes, ["balanced_accuracy", "f1", "roc_auc", "average_precision"]):
        sns.barplot(data=detail, x="model", y=f"holdout_{metric}", hue="model", hue_order=MODEL_ORDER, order=MODEL_ORDER, palette=palette, errorbar="sd", legend=False, ax=ax)
        ax.set_title(METRIC_LABELS[metric], fontweight="bold")
        ax.set_xlabel("")
        ax.set_ylabel("Média ± DP")
        ax.set_xticks(range(4), [MODEL_LABELS[m].replace("Regressão ", "") for m in MODEL_ORDER], rotation=28, ha="right")
    fig.suptitle("Desempenho de classificação no conjunto holdout", fontweight="bold", y=1.04)
    fig.savefig(directory / "fig1_classification_comparison.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 6.5))
    sns.boxplot(data=scores, x="model", y="composite_score", hue="model", hue_order=MODEL_ORDER, order=MODEL_ORDER, palette=palette, legend=False, ax=ax, width=0.55)
    sns.stripplot(data=scores, x="model", y="composite_score", order=MODEL_ORDER, color="#222222", size=6, jitter=0.12, ax=ax)
    ax.set_title("Índice composto por repetição", fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("Índice composto (0–100)")
    ax.set_xticks(range(4), [MODEL_LABELS[m] for m in MODEL_ORDER], rotation=20, ha="right")
    fig.savefig(directory / "fig2_composite_index.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(10, 9), constrained_layout=True)
    for ax, model in zip(axes.flat, MODEL_ORDER):
        subset = predictions[predictions.model == model]
        matrix = pd.crosstab(subset.actual, subset.predicted).reindex(index=[0, 1], columns=[0, 1], fill_value=0)
        sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", cbar=False, ax=ax)
        ax.set_title(MODEL_LABELS[model], fontweight="bold")
        ax.set_xlabel("Predito")
        ax.set_ylabel("Real")
    fig.suptitle("Matrizes de confusão agregadas nos holdouts", fontweight="bold", y=1.02)
    fig.savefig(directory / "fig3_confusion_matrices.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    return ["figures/fig1_classification_comparison.png", "figures/fig2_composite_index.png", "figures/fig3_confusion_matrices.png"]


def f(value: float, digits: int = 3) -> str:
    return "—" if pd.isna(value) else f"{value:.{digits}f}"


def create_report(results: dict[str, Any], input_path: Path, output_path: Path) -> None:
    detail, summary, predictions = extract(results)
    global_tests, pair_tests = tests(detail)
    score_values, score_summary = composite(detail)
    figures = figure_paths(detail, predictions, score_values, output_path.parent / "figures")
    meta = results["metadata"]
    winner = score_summary.iloc[0].model
    table_rows = []
    for _, row in summary.iterrows():
        table_rows.append({"Modelo": MODEL_LABELS[row.model], "CV F1": f"{f(row.cv_f1_mean)} ± {f(row.cv_f1_std)}", "CV ROC-AUC": f"{f(row.cv_roc_auc_mean)} ± {f(row.cv_roc_auc_std)}", "CV PR-AUC": f"{f(row.cv_average_precision_mean)} ± {f(row.cv_average_precision_std)}", "Holdout F1": f"{f(row.holdout_f1_mean)} ± {f(row.holdout_f1_std)}", "Holdout ROC-AUC": f"{f(row.holdout_roc_auc_mean)} ± {f(row.holdout_roc_auc_std)}", "Holdout PR-AUC": f"{f(row.holdout_average_precision_mean)} ± {f(row.holdout_average_precision_std)}"})
    score_table = score_summary.rename(columns={"model": "Modelo", "composite_mean": "Índice médio", "composite_std": "DP", "balanced_accuracy_mean": "Balanced accuracy", "f1_mean": "F1", "roc_auc_mean": "ROC-AUC", "average_precision_mean": "PR-AUC"}).copy()
    score_table["Modelo"] = score_table["Modelo"].map(MODEL_LABELS)
    score_table = score_table[["Modelo", "Índice médio", "DP", "Balanced accuracy", "F1", "ROC-AUC", "PR-AUC"]]
    gt = global_tests.copy(); gt["metric"] = gt.metric.map(METRIC_LABELS); gt = gt.rename(columns={"metric": "Métrica", "statistic": "χ² Friedman", "p_value": "p-valor", "n_repetitions": "n", "significant": "Sig. (α=0,05)"})[["Métrica", "χ² Friedman", "p-valor", "n", "Sig. (α=0,05)"]]
    pt = pair_tests.copy(); pt["metric"] = pt.metric.map(METRIC_LABELS); pt["model_a"] = pt.model_a.map(MODEL_LABELS); pt["model_b"] = pt.model_b.map(MODEL_LABELS); pt = pt.rename(columns={"metric": "Métrica", "model_a": "Modelo A", "model_b": "Modelo B", "statistic": "W", "p_value": "p bruto", "p_holm": "p Holm", "effect": "r bisserial", "significant": "Sig. (α=0,05)"})[["Métrica", "Modelo A", "Modelo B", "W", "p bruto", "p Holm", "r bisserial", "Sig. (α=0,05)"]]
    report = f"""# Relatório de desempenho — classificação de fibrilação atrial

## Resumo executivo

Este relatório avalia quatro classificadores para distinguir **PAF (fibrilação atrial paroxística)** de **NAF (ausência de fibrilação atrial)** no dataset [10,000 RR Interval Data](https://doi.org/10.6084/m9.figshare.28000112.v2). O arquivo original contém sequências de intervalos RR de gravações Holter de 24 horas. Para evitar vazamento entre batimentos correlacionados, a unidade analítica foi definida como uma gravação: cada arquivo foi resumido por estatísticas RR e dividido entre treino e teste como uma observação única.

Foram utilizados cinco ciclos com sementes distintas ({', '.join(map(str, meta['seeds']))}), holdout estratificado de 20% e validação cruzada `StratifiedKFold` de cinco folds. O melhor índice composto médio foi do modelo **{MODEL_LABELS[winner]}**. A métrica composta dá peso igual a balanced accuracy, F1, ROC-AUC e PR-AUC; como as classes são desbalanceadas (9.500 NAF e 500 PAF), PR-AUC e recall da classe PAF devem receber atenção especial.

## 1. Dados e preparação

- **Dataset:** {meta['dataset_name']}
- **Fonte:** [Figshare](https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112)
- **DOI:** [10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2)
- **Registros analíticos:** {meta['complete_rows']}
- **Classes:** NAF = 0 ({meta['class_distribution']['0']}), PAF = 1 ({meta['class_distribution']['1']})
- **Variáveis de entrada:** {', '.join(f'`{x}`' for x in meta['features'])}
- **Alvo:** `{meta['target']}`
- **Pré-processamento:** remoção do identificador `record_id`, agregação de sequências RR e exclusão de valores ausentes/inválidos

A tabela derivada contém estatísticas de posição e dispersão (`mean`, `std`, quartis, mínimo e máximo), contagem de intervalos válidos e frações de intervalos válidos/ruidosos. O rótulo foi preservado no nível da gravação, evitando que a divisão aleatória separe linhas do mesmo Holter em partições diferentes.

## 2. Modelos e protocolo

O modelo linear solicitado foi operacionalizado como **Regressão Logística**; KNN, SVC e Random Forest foram implementados como classificadores. Foram usadas ponderações de classe quando suportadas para reduzir o impacto do desbalanceamento. As métricas reportadas são accuracy, balanced accuracy, precisão, recall, F1, ROC-AUC e PR-AUC (average precision). Valores maiores são melhores em todas elas.

## 3. Resultados comparativos

**Tabela 1 — Média ± desvio-padrão entre as cinco repetições.**

{pd.DataFrame(table_rows).to_markdown(index=False)}

![Figura 1 — Comparação das métricas de classificação.]({figures[0]})

*Figura 1 — Desempenho médio e desvio-padrão nos conjuntos holdout. A PR-AUC é especialmente informativa para a classe PAF minoritária.*

## 4. Índice composto de performance

O índice foi calculado em cada repetição por normalização min–max entre os quatro modelos, sempre com orientação crescente, e depois pela média simples de quatro componentes: balanced accuracy, F1, ROC-AUC e PR-AUC. A escala 0–100 é relativa aos modelos comparados e não representa uma probabilidade de acerto.

**Tabela 2 — Índice composto e componentes médios.**

{score_table.to_markdown(index=False, floatfmt='.2f')}

![Figura 2 — Distribuição do índice composto.]({figures[1]})

*Figura 2 — Distribuição do índice composto nas cinco repetições; pontos pretos representam ciclos individuais.*

## 5. Testes estatísticos

Os cinco holdouts foram tratados como blocos pareados por semente. O teste global de Friedman foi aplicado às quatro métricas do índice. Comparações par a par usaram Wilcoxon pareado, com ajuste de Holm para múltiplas comparações. Pelo baixo número de repetições, os resultados são exploratórios e devem ser lidos junto com os tamanhos de efeito.

**Tabela 3 — Testes globais de Friedman.**

{gt.to_markdown(index=False, floatfmt='.4f')}

**Tabela 4 — Wilcoxon pareado com correção de Holm.**

{pt.to_markdown(index=False, floatfmt='.4f')}

## 6. Matrizes de confusão

![Figura 3 — Matrizes de confusão agregadas.]({figures[2]})

*Figura 3 — Contagens agregadas dos cinco conjuntos holdout. A classe positiva é PAF (1).* 

## 7. Interpretação e limitações

O desempenho deve ser interpretado com cautela. O dataset apresenta forte desbalanceamento entre NAF e PAF, possíveis artefatos (`label = -1` no arquivo bruto), dependência temporal e múltiplos intervalos provenientes da mesma gravação. A agregação por gravação reduz o risco de leakage, mas também comprime a dinâmica do sinal e pode limitar a capacidade de detectar episódios curtos de PAF.

A origem clínica, a instituição de coleta e a população do estudo podem limitar a validade externa. A licença e o artigo associado devem ser consultados antes de qualquer redistribuição ou uso comercial. O download público não deve ser interpretado como autorização irrestrita para dados derivados ou aplicações clínicas. Nenhum resultado deste relatório deve ser usado como diagnóstico médico.

## 8. Reprodutibilidade

O preparador é `prepare_rr_dataset.py`; o leitor é `src/read_data.py`; a avaliação é `run_models.py`; e este documento é gerado por `generate_report.py`. O JSON completo está em `results/model_results.json`. Ambiente: Python `{meta['python']}`, NumPy `{meta['numpy']}`, scikit-learn `{meta['scikit_learn']}`. Resultados produzidos em `{meta['generated_at_utc']}`.

## Referências

1. [Dataset Figshare — 10,000 RR Interval Data](https://doi.org/10.6084/m9.figshare.28000112.v2).
2. [Zhang et al. (2025), Clinician-artificial intelligence collaboration](https://doi.org/10.1016/j.medj.2025.100668).
3. [Registro/API do dataset](https://api.figshare.com/v2/articles/28000112).

*Relatório gerado em {datetime.now(timezone.utc).isoformat()}.*
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    score_values.to_csv(output_path.parent / "composite_scores_by_repetition.csv", index=False)
    global_tests.to_csv(output_path.parent / "friedman_tests.csv", index=False)
    pair_tests.to_csv(output_path.parent / "wilcoxon_pairwise_tests.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="results/model_results.json")
    parser.add_argument("--output", default="reports/model_performance_report.md")
    args = parser.parse_args()
    create_report(load(Path(args.input)), Path(args.input), Path(args.output))
    print(f"Relatório salvo em: {args.output}")


if __name__ == "__main__":
    main()

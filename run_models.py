#!/usr/bin/env python3
"""Avalia modelos de regressão com 5-fold repetido e salva resultados em JSON.

O carregamento dos dados é delegado a ``src/read_data.py``. Como o alvo UCS é
contínuo, o modelo solicitado como SVC é implementado como SVR, sua variante
de regressão, para que R2, RMSE e MAPE sejam métricas apropriadas.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import sklearn
from sklearn.base import clone
from sklearn.ensemble import RandomForestRegressor
from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, root_mean_squared_error
from sklearn.model_selection import KFold
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

from src.read_data import read_data


DEFAULT_SEEDS = [101, 202, 303, 404, 505]


def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float | int]:
    """Calcula R2, RMSE e MAPE, tratando zeros no alvo de forma explícita."""
    actual = np.asarray(y_true, dtype=float).reshape(-1)
    predicted = np.asarray(y_pred, dtype=float).reshape(-1)
    nonzero = actual != 0
    if not np.any(nonzero):
        mape = float("nan")
    else:
        mape = float(np.mean(np.abs((actual[nonzero] - predicted[nonzero]) / actual[nonzero])) * 100)
    return {
        "r2": float(r2_score(actual, predicted)),
        "rmse": float(root_mean_squared_error(actual, predicted)),
        "mape_percent": mape,
        "n_samples": int(actual.size),
        "n_zero_targets_excluded_from_mape": int((~nonzero).sum()),
    }


def model_factories(seed: int) -> dict[str, Any]:
    """Retorna modelos independentes para a semente da repetição atual."""
    return {
        "linear": Pipeline([
            ("scaler", StandardScaler()),
            ("model", LinearRegression()),
        ]),
        "knn": Pipeline([
            ("scaler", StandardScaler()),
            ("model", KNeighborsRegressor(n_neighbors=5, weights="distance")),
        ]),
        # Para um alvo contínuo, SVR é a versão de regressão do SVC solicitado.
        "svc": Pipeline([
            ("scaler", StandardScaler()),
            ("model", SVR(kernel="rbf", C=10.0, epsilon=0.1)),
        ]),
        "random_forest": RandomForestRegressor(
            n_estimators=300,
            random_state=seed,
            n_jobs=-1,
        ),
    }


def json_safe(value: Any) -> Any:
    """Converte tipos NumPy e NaN para valores serializáveis em JSON."""
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        value = float(value)
    if isinstance(value, float) and not np.isfinite(value):
        return None
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    return value


def run_experiment(data_path: str, output_path: str, seeds: list[int]) -> dict[str, Any]:
    all_repetitions: list[dict[str, Any]] = []
    aggregate: dict[str, dict[str, list[float]]] = {}

    for repetition, seed in enumerate(seeds, start=1):
        dataset = read_data(data_path, test_size=0.20, random_state=seed)
        X_train = np.asarray(dataset["X_train"], dtype=float)
        y_train = np.asarray(dataset["y_train"], dtype=float).reshape(-1)
        X_holdout = np.asarray(dataset["X_test"], dtype=float)
        y_holdout = np.asarray(dataset["y_test"], dtype=float).reshape(-1)
        splitter = KFold(n_splits=5, shuffle=True, random_state=seed)

        repetition_result: dict[str, Any] = {
            "repetition": repetition,
            "seed": seed,
            "split": {
                "test_size": 0.20,
                "train_samples": int(len(y_train)),
                "holdout_samples": int(len(y_holdout)),
                "features": list(dataset["feature_names"]),
            },
            "models": {},
        }

        for model_name, template in model_factories(seed).items():
            fold_results = []
            for fold, (fit_idx, test_idx) in enumerate(splitter.split(X_train), start=1):
                model = clone(template)
                model.fit(X_train[fit_idx], y_train[fit_idx])
                predictions = model.predict(X_train[test_idx])
                fold_results.append({
                    "fold": fold,
                    "train_samples": int(len(fit_idx)),
                    "test_samples": int(len(test_idx)),
                    "metrics": calculate_metrics(y_train[test_idx], predictions),
                })

            final_model = clone(template)
            final_model.fit(X_train, y_train)
            holdout_predictions = final_model.predict(X_holdout)
            holdout_metrics = calculate_metrics(y_holdout, holdout_predictions)
            cv_metric_values = {
                metric: [fold["metrics"][metric] for fold in fold_results]
                for metric in ("r2", "rmse", "mape_percent")
            }
            cv_summary = {
                metric: {
                    "mean": float(np.mean(values)),
                    "std": float(np.std(values, ddof=1)),
                    "min": float(np.min(values)),
                    "max": float(np.max(values)),
                }
                for metric, values in cv_metric_values.items()
            }
            repetition_result["models"][model_name] = {
                "model_type": type(template).__name__,
                "parameters": {
                    key: repr(value) for key, value in template.get_params(deep=True).items()
                },
                "cv_5_fold": {"folds": fold_results, "summary": cv_summary},
                "holdout_test": {
                    "metrics": holdout_metrics,
                    "predictions": [float(x) for x in holdout_predictions],
                    "actual": [float(x) for x in y_holdout],
                },
            }
            aggregate.setdefault(model_name, {"cv_r2": [], "cv_rmse": [], "cv_mape_percent": [], "holdout_r2": [], "holdout_rmse": [], "holdout_mape_percent": []})
            aggregate[model_name]["cv_r2"].append(cv_summary["r2"]["mean"])
            aggregate[model_name]["cv_rmse"].append(cv_summary["rmse"]["mean"])
            aggregate[model_name]["cv_mape_percent"].append(cv_summary["mape_percent"]["mean"])
            aggregate[model_name]["holdout_r2"].append(holdout_metrics["r2"])
            aggregate[model_name]["holdout_rmse"].append(holdout_metrics["rmse"])
            aggregate[model_name]["holdout_mape_percent"].append(holdout_metrics["mape_percent"])
        all_repetitions.append(repetition_result)

    aggregate_summary = {}
    for model_name, metrics in aggregate.items():
        aggregate_summary[model_name] = {
            metric: {
                "mean": float(np.mean(values)),
                "std": float(np.std(values, ddof=1)),
                "values_by_repetition": values,
            }
            for metric, values in metrics.items()
        }

    output = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "script": "run_models.py",
            "data_path": str(data_path),
            "target": "UCS (Mpa)",
            "features": list(read_data(data_path, test_size=0.20, random_state=seeds[0])["feature_names"]),
            "requested_models": ["linear", "knn", "svc", "random_forest"],
            "svc_note": "SVC was implemented as SVR because UCS is a continuous regression target.",
            "cross_validation": {"method": "KFold", "n_splits": 5, "shuffle": True},
            "n_repetitions": len(seeds),
            "seeds": seeds,
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
        },
        "aggregate_summary": aggregate_summary,
        "repetitions": all_repetitions,
    }
    output = json_safe(output)
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data/data.csv", help="Caminho do CSV")
    parser.add_argument("--output", default="results/model_results.json", help="Caminho do JSON de saída")
    parser.add_argument("--seeds", nargs="+", type=int, default=DEFAULT_SEEDS, help="5 sementes distintas")
    args = parser.parse_args()
    if len(args.seeds) != 5 or len(set(args.seeds)) != 5:
        parser.error("forneça exatamente 5 sementes distintas")
    result = run_experiment(args.data, args.output, args.seeds)
    print(f"Resultados salvos em: {args.output}")
    for model, values in result["aggregate_summary"].items():
        cv = values
        print(f"{model}: CV R2={cv['cv_r2']['mean']:.4f}, CV RMSE={cv['cv_rmse']['mean']:.4f}, CV MAPE={cv['cv_mape_percent']['mean']:.2f}% | "
              f"holdout R2={cv['holdout_r2']['mean']:.4f}, holdout RMSE={cv['holdout_rmse']['mean']:.4f}, holdout MAPE={cv['holdout_mape_percent']['mean']:.2f}%")


if __name__ == "__main__":
    main()

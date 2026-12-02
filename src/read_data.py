# -*- coding: utf-8 -*-
"""Leitura padronizada do dataset tabular de intervalos RR para arritmia.

A tabela de entrada tem uma linha por gravação Holter, construída por
``prepare_rr_dataset.py`` a partir dos arquivos oficiais do Figshare. Cada
linha resume uma sequência RR inteira; portanto, a divisão treino/teste ocorre
por gravação e não por batimento.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split


DEFAULT_FEATURES = [
    "rr_mean_ms",
    "rr_std_ms",
    "rr_min_ms",
    "rr_q25_ms",
    "rr_median_ms",
    "rr_q75_ms",
    "rr_max_ms",
    "n_intervals",
    "valid_fraction",
    "noise_fraction",
]
DEFAULT_TARGET = "label"
DEFAULT_DATASET_NAME = "10,000 RR Interval Data (9500 NAF & 500 PAF)"
DEFAULT_REFERENCE = "https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112"


def read_data(
    path="data/data.csv",
    test_size=0.20,
    random_state=42,
    target_name=DEFAULT_TARGET,
    feature_names=None,
    sep=",",
):
    """Leia a tabela por gravação e devolva treino/teste estratificados."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {path.resolve()}")
    frame = pd.read_csv(path, header=0, sep=sep)
    if feature_names is None:
        feature_names = DEFAULT_FEATURES
    feature_names = list(feature_names)
    required = feature_names + [target_name]
    missing_columns = [column for column in required if column not in frame.columns]
    if missing_columns:
        raise KeyError(f"Colunas ausentes no dataset: {missing_columns}")

    frame = frame[required].replace([np.inf, -np.inf], np.nan).dropna().reset_index(drop=True)
    frame[target_name] = pd.to_numeric(frame[target_name], errors="raise").astype(int)
    if frame[target_name].nunique() != 2:
        raise ValueError("O protocolo atual exige exatamente duas classes no alvo")

    X_train, X_test, y_train, y_test = train_test_split(
        frame[feature_names],
        frame[target_name],
        test_size=test_size,
        random_state=random_state,
        stratify=frame[target_name],
    )
    classes = sorted(int(value) for value in frame[target_name].unique())
    return {
        "task": "classification",
        "name": DEFAULT_DATASET_NAME,
        "feature_names": np.array(feature_names),
        "target_names": [target_name],
        "class_names": ["NAF", "PAF"],
        "classes": classes,
        "n_samples": int(X_train.shape[0]),
        "n_features": int(X_train.shape[1]),
        "n_complete_rows": int(frame.shape[0]),
        "class_distribution": {str(k): int(v) for k, v in frame[target_name].value_counts().sort_index().items()},
        "X_train": X_train.values,
        "y_train": y_train.values,
        "X_test": X_test.values,
        "y_test": y_test.values,
        "targets": [target_name],
        "descriptions": "Registro Holter agregado; 0=NAF e 1=PAF.",
        "reference": DEFAULT_REFERENCE,
        "dropped_columns": ["record_id"],
        "missing_rows_dropped": int(pd.read_csv(path, header=0, sep=sep)[required].isna().any(axis=1).sum()),
    }


if __name__ == "__main__":
    dataset = read_data()
    print(f"Dataset: {dataset['name']}")
    print(f"Linhas: {dataset['n_complete_rows']}; treino: {dataset['X_train'].shape}; teste: {dataset['X_test'].shape}")
    print(f"Entradas: {list(dataset['feature_names'])}")
    print(f"Classes: {dataset['class_distribution']}")

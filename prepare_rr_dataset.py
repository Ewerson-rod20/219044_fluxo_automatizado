#!/usr/bin/env python3
"""Converte o ZIP de intervalos RR em uma tabela por registro Holter.

A unidade de modelagem é o arquivo/gravação, não cada batimento. Isso evita
que intervalos da mesma gravação caiam simultaneamente em treino e teste.
"""

from __future__ import annotations

import argparse
import csv
import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd


FEATURE_COLUMNS = [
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


def summarize_member(zf: zipfile.ZipFile, member: str) -> dict[str, float | int | str]:
    name = Path(member).stem.upper()
    target = 1 if name.startswith("PAF") else 0
    raw = zf.read(member)
    frame = pd.read_csv(io.BytesIO(raw))
    required = {"rr_interval", "label"}
    if not required.issubset(frame.columns):
        raise ValueError(f"{member} não contém as colunas esperadas: {required}")
    rr = pd.to_numeric(frame["rr_interval"], errors="coerce").to_numpy(dtype=float)
    labels = pd.to_numeric(frame["label"], errors="coerce").to_numpy(dtype=float)
    finite = np.isfinite(rr)
    positive = finite & (rr > 0)
    valid = positive & np.isin(labels, [0, 1])
    values = rr[valid]
    if values.size == 0:
        raise ValueError(f"{member} não contém intervalos RR válidos")
    return {
        "record_id": name,
        "rr_mean_ms": float(np.mean(values)),
        "rr_std_ms": float(np.std(values, ddof=1)) if values.size > 1 else 0.0,
        "rr_min_ms": float(np.min(values)),
        "rr_q25_ms": float(np.quantile(values, 0.25)),
        "rr_median_ms": float(np.median(values)),
        "rr_q75_ms": float(np.quantile(values, 0.75)),
        "rr_max_ms": float(np.max(values)),
        "n_intervals": int(values.size),
        "valid_fraction": float(values.size / max(len(rr), 1)),
        "noise_fraction": float(np.sum(labels == -1) / max(len(labels), 1)),
        "label": target,
    }


def build_dataset(zip_path: Path, output_path: Path) -> pd.DataFrame:
    rows = []
    with zipfile.ZipFile(zip_path) as zf:
        members = sorted(
            name for name in zf.namelist()
            if name.lower().endswith(".csv") and not name.endswith("/")
        )
        for index, member in enumerate(members, start=1):
            rows.append(summarize_member(zf, member))
            if index % 1000 == 0:
                print(f"Processados: {index}/{len(members)}")
    frame = pd.DataFrame(rows, columns=["record_id", *FEATURE_COLUMNS, "label"])
    frame.sort_values("record_id").reset_index(drop=True).to_csv(output_path, index=False)
    return frame


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", default="data/selected/rr_interval/rri_data.zip")
    parser.add_argument("--output", default="data/data.csv")
    args = parser.parse_args()
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    frame = build_dataset(Path(args.zip), output_path)
    print(f"Tabela salva em: {output_path}")
    print(f"Shape: {frame.shape}; classes: {frame['label'].value_counts().sort_index().to_dict()}")
    print(f"Features: {FEATURE_COLUMNS}")


if __name__ == "__main__":
    main()

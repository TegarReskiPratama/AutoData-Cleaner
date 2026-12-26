"""Deterministic, opt-in cleaning transformations and audit report."""
from dataclasses import dataclass
import pandas as pd

@dataclass(frozen=True)
class CleanOptions:
    strip_text: bool = True
    missing: str = "keep"  # keep, drop, impute
    deduplicate: bool = True
    normalize: bool = False

def read_csv(source, max_rows=200_000):
    frame = pd.read_csv(source, nrows=max_rows + 1)
    if len(frame) > max_rows or len(frame.columns) > 200:
        raise ValueError("Dataset exceeds 200,000 rows or 200 columns.")
    return frame

def clean(frame: pd.DataFrame, options: CleanOptions = CleanOptions()):
    if options.missing not in {"keep", "drop", "impute"}:
        raise ValueError("Unsupported missing value strategy")
    df = frame.copy(deep=True)
    before = {"rows": int(len(df)), "missing_cells": int(df.isna().sum().sum()),
              "duplicate_rows": int(df.duplicated().sum())}
    if options.strip_text:
        for column in df.select_dtypes(include=["object", "string"]).columns:
            df[column] = df[column].map(lambda x: x.strip() if isinstance(x, str) else x)
            df[column] = df[column].replace("", pd.NA)
    if options.missing == "drop":
        df = df.dropna()
    elif options.missing == "impute":
        for column in df.columns:
            series = df[column]
            if series.isna().any():
                valid = series.dropna()
                if valid.empty: continue
                if pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series):
                    value = valid.median()
                else:
                    modes = valid.mode()
                    if modes.empty: continue
                    value = modes.iloc[0]
                df[column] = series.fillna(value)
    if options.deduplicate:
        df = df.drop_duplicates()
    if options.normalize:
        for column in df.select_dtypes(include="number").columns:
            series = df[column]
            minval, maxval = series.min(), series.max()
            if pd.notna(minval) and pd.notna(maxval):
                df[column] = (series - minval) / (maxval - minval) if maxval != minval else series * 0
    df = df.reset_index(drop=True)
    after = {"rows": int(len(df)), "missing_cells": int(df.isna().sum().sum()),
             "duplicate_rows": int(df.duplicated().sum())}
    return df, {"before": before, "after": after, "options": options.__dict__, "rows_removed": before["rows"]-after["rows"]}

def as_csv(frame):
    return frame.to_csv(index=False).encode("utf-8")

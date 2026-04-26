"""
Data Preprocessing Module
=========================
Handles loading, cleaning, encoding, and splitting the Telco Customer Churn dataset.
All configurable values are read from config.yaml.
"""

import logging
from pathlib import Path
from shutil import copyfileobj
from typing import Tuple
from urllib.error import URLError
from urllib.request import urlopen

import numpy as np
import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

logger = logging.getLogger(__name__)

_DEFAULT_TELCO_DATASET_NAME = "Telco-Customer-Churn.csv"
_DEFAULT_TELCO_DATASET_URLS = [
    "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv",
    "https://raw.githubusercontent.com/blastchar/telco-customer-churn/master/Telco-Customer-Churn.csv",
]


_REQUIRED_CONFIG_PATHS = [
    ("data", "raw_path"),
    ("data", "test_size"),
    ("data", "random_state"),
    ("features", "target"),
    ("features", "drop_columns"),
    ("features", "binary_columns"),
    ("features", "categorical_columns"),
]


def _validate_config(config: dict) -> None:
    """Validate the minimum config structure required by preprocessing."""
    missing = []
    for section, key in _REQUIRED_CONFIG_PATHS:
        if section not in config or key not in config[section]:
            missing.append(f"{section}.{key}")

    if missing:
        joined = ", ".join(missing)
        raise KeyError(f"Missing required configuration keys: {joined}")


def load_config(config_path: str = "config.yaml") -> dict:
    """Load configuration from YAML file."""
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Configuration file not found at '{config_path}'. "
            "Set CONFIG_PATH or pass --config with a valid file path."
        )

    with path.open("r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    if not isinstance(config, dict):
        raise ValueError(f"Invalid configuration in '{config_path}'. Expected a YAML object at the root.")

    _validate_config(config)
    return config


def load_data(file_path: str) -> pd.DataFrame:
    """
    Load raw CSV data and perform initial type corrections.

    Args:
        file_path: Path to the raw Telco-Customer-Churn.csv file.

    Returns:
        DataFrame with corrected types.
    """
    raw_path = Path(file_path)
    if not raw_path.exists():
        if raw_path.name == _DEFAULT_TELCO_DATASET_NAME:
            raw_path.parent.mkdir(parents=True, exist_ok=True)
            download_errors = []

            for dataset_url in _DEFAULT_TELCO_DATASET_URLS:
                try:
                    logger.warning(
                        "Raw dataset missing at %s. Attempting download from %s",
                        file_path,
                        dataset_url,
                    )
                    with urlopen(dataset_url, timeout=45) as response, raw_path.open("wb") as out_file:
                        copyfileobj(response, out_file)
                    logger.info("Downloaded dataset to %s", file_path)
                    break
                except (OSError, URLError, TimeoutError) as exc:
                    download_errors.append(f"{dataset_url} -> {exc}")
            else:
                joined_errors = "; ".join(download_errors)
                raise FileNotFoundError(
                    "Raw dataset not found at "
                    f"'{file_path}', and automatic download failed. "
                    "Place Telco-Customer-Churn.csv in data/raw/ or update data.raw_path in config.yaml. "
                    f"Download attempts: {joined_errors}"
                )
        else:
            raise FileNotFoundError(
                "Raw dataset not found at "
                f"'{file_path}'. Place Telco-Customer-Churn.csv in data/raw/ "
                "or update data.raw_path in config.yaml."
            )

    logger.info("Loading raw data from %s", file_path)
    df = pd.read_csv(raw_path)
    logger.info("Loaded %d rows, %d columns", df.shape[0], df.shape[1])

    required_columns = {"TotalCharges", "Churn"}
    missing_cols = sorted(required_columns - set(df.columns))
    if missing_cols:
        raise ValueError(
            "Input dataset is missing required columns: "
            f"{', '.join(missing_cols)}"
        )

    # TotalCharges has whitespace strings for new customers → convert to numeric
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    n_missing = df["TotalCharges"].isna().sum()
    if n_missing > 0:
        median_val = df["TotalCharges"].median()
        df["TotalCharges"] = df["TotalCharges"].fillna(median_val)
        logger.info("Imputed %d missing TotalCharges with median (%.2f)", n_missing, median_val)

    return df


def encode_binary_columns(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    """
    Encode binary Yes/No columns to 1/0.

    Args:
        df: Input DataFrame.
        columns: List of column names with Yes/No values.

    Returns:
        DataFrame with binary columns encoded.
    """
    for col in columns:
        if col in df.columns:
            df[col] = df[col].map({"Yes": 1, "No": 0})
    logger.info("Encoded %d binary columns", len(columns))
    return df


def encode_categorical_columns(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    """
    One-hot encode multi-class categorical columns.

    Args:
        df: Input DataFrame.
        columns: List of categorical column names.

    Returns:
        DataFrame with one-hot encoded columns (original columns dropped).
    """
    existing = [c for c in columns if c in df.columns]
    df = pd.get_dummies(df, columns=existing, drop_first=True, dtype=int)
    logger.info("One-hot encoded %d categorical columns", len(existing))
    return df


def encode_target(df: pd.DataFrame, target_col: str) -> pd.DataFrame:
    """
    Label-encode the target column (Yes→1, No→0).

    Args:
        df: Input DataFrame.
        target_col: Name of the target column.

    Returns:
        DataFrame with encoded target.
    """
    df[target_col] = df[target_col].map({"Yes": 1, "No": 0})
    churn_rate = df[target_col].mean()
    logger.info("Target encoded. Churn rate: %.2f%%", churn_rate * 100)
    return df


def preprocess(config: dict) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """
    Run the full preprocessing pipeline.

    Args:
        config: Configuration dictionary loaded from config.yaml.

    Returns:
        Tuple of (X_train, X_test, y_train, y_test).
    """
    data_cfg = config["data"]
    feat_cfg = config["features"]

    # Load
    df = load_data(data_cfg["raw_path"])

    # Encode target
    df = encode_target(df, feat_cfg["target"])

    # Encode binary columns
    df = encode_binary_columns(df, feat_cfg["binary_columns"])

    # Encode categorical columns
    df = encode_categorical_columns(df, feat_cfg["categorical_columns"])

    # Drop non-feature columns
    drop_cols = [c for c in feat_cfg["drop_columns"] if c in df.columns]
    df.drop(columns=drop_cols, inplace=True)
    logger.info("Dropped columns: %s", drop_cols)

    # Split
    target = feat_cfg["target"]
    X = df.drop(columns=[target])
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=data_cfg["test_size"],
        random_state=data_cfg["random_state"],
        stratify=y,
    )
    logger.info(
        "Train/test split: %d train, %d test (%.0f%% test)",
        len(X_train), len(X_test), data_cfg["test_size"] * 100,
    )

    return X_train, X_test, y_train, y_test

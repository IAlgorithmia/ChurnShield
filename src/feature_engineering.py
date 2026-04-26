"""
Feature Engineering Module
==========================
Creates temporal, behavioral, and interaction features from the preprocessed data.
All feature definitions are driven by config.yaml.
"""

import logging
from typing import List

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def add_tenure_bins(df: pd.DataFrame, bins: List[int], labels: List[str]) -> pd.DataFrame:
    """
    Bucket tenure into categorical bins.

    Args:
        df: DataFrame with a 'tenure' column.
        bins: Bin edge values (e.g., [0, 12, 24, 48, 72, 120]).
        labels: Labels for each bin (e.g., ['0-12', '12-24', ...]).

    Returns:
        DataFrame with 'tenure_bin' column added (one-hot encoded).
    """
    df["tenure_bin"] = pd.cut(df["tenure"], bins=bins, labels=labels, include_lowest=True)
    df = pd.get_dummies(df, columns=["tenure_bin"], prefix="tenure_bin", dtype=int)
    logger.info("Added tenure bin features with %d bins", len(labels))
    return df


def add_charge_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create charge-derived features measuring spending velocity and recency.

    Features:
        - monthly_charge_per_tenure: MonthlyCharges / (tenure + 1)
          Higher values → customer paying a lot relative to how long they've stayed.
        - charge_ratio: MonthlyCharges / (TotalCharges + 1)
          Higher values → recent spend dominates total spend (newer customers).

    Args:
        df: DataFrame with 'MonthlyCharges', 'TotalCharges', 'tenure' columns.

    Returns:
        DataFrame with charge features added.
    """
    df["monthly_charge_per_tenure"] = df["MonthlyCharges"] / (df["tenure"] + 1)
    df["charge_ratio"] = df["MonthlyCharges"] / (df["TotalCharges"] + 1)
    logger.info("Added charge velocity features")
    return df


def add_service_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create service-related aggregate features.

    Features:
        - total_services: Count of active services (Phone, Internet add-ons, Streaming).
        - has_premium_support: 1 if customer has BOTH OnlineSecurity and TechSupport.

    Args:
        df: DataFrame with one-hot encoded service columns.

    Returns:
        DataFrame with service features added.
    """
    # Count active services by looking for relevant one-hot columns
    service_indicators = [
        "PhoneService",
        "MultipleLines_Yes",
        "InternetService_Fiber optic",
        "InternetService_DSL",
        "OnlineSecurity_Yes",
        "OnlineBackup_Yes",
        "DeviceProtection_Yes",
        "TechSupport_Yes",
        "StreamingTV_Yes",
        "StreamingMovies_Yes",
    ]
    existing = [c for c in service_indicators if c in df.columns]
    df["total_services"] = df[existing].sum(axis=1)

    # Premium support: both security and tech support active
    security_col = "OnlineSecurity_Yes" if "OnlineSecurity_Yes" in df.columns else None
    support_col = "TechSupport_Yes" if "TechSupport_Yes" in df.columns else None

    if security_col and support_col:
        df["has_premium_support"] = ((df[security_col] == 1) & (df[support_col] == 1)).astype(int)
    else:
        df["has_premium_support"] = 0

    logger.info("Added service features (total_services, has_premium_support)")
    return df


def add_interaction_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create interaction features capturing compound risk signals.

    Features:
        - contract_monthly_interaction: 1 if month-to-month contract AND tenure < 12 months.
          This combination is a strong churn indicator.
        - autopay_flag: 1 if payment method is automatic (bank transfer or credit card).
          Auto-pay customers are stickier.

    Args:
        df: DataFrame with contract and payment columns.

    Returns:
        DataFrame with interaction features added.
    """
    # Month-to-month + low tenure interaction
    mtm_col = "Contract_Month-to-month"
    if mtm_col not in df.columns:
        # After one-hot with drop_first, month-to-month might not exist
        # Check for alternative naming
        mtm_col = None
        for col in df.columns:
            if "month" in col.lower() and "contract" in col.lower():
                mtm_col = col
                break

    low_tenure_cols = [c for c in df.columns if c.startswith("tenure_bin_0-12")]
    low_tenure = df[low_tenure_cols[0]] if low_tenure_cols else 0

    if mtm_col and mtm_col in df.columns:
        df["contract_monthly_interaction"] = (df[mtm_col] * low_tenure).astype(int)
    else:
        df["contract_monthly_interaction"] = 0

    # Auto-pay flag
    autopay_cols = [c for c in df.columns if "automatic" in c.lower() or "auto" in c.lower()]
    if autopay_cols:
        df["autopay_flag"] = df[autopay_cols].max(axis=1).astype(int)
    else:
        df["autopay_flag"] = 0

    logger.info("Added interaction features (contract_monthly_interaction, autopay_flag)")
    return df


def engineer_features(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Run the full feature engineering pipeline.

    Args:
        df: Preprocessed DataFrame.
        config: Configuration dictionary from config.yaml.

    Returns:
        DataFrame with all engineered features added.
    """
    feat_cfg = config["features"]

    original_cols = len(df.columns)

    df = add_tenure_bins(df, feat_cfg["tenure_bins"], feat_cfg["tenure_labels"])
    df = add_charge_features(df)
    df = add_service_features(df)
    df = add_interaction_features(df)

    new_cols = len(df.columns) - original_cols
    logger.info("Feature engineering complete. Added %d new features (total: %d)", new_cols, len(df.columns))

    return df

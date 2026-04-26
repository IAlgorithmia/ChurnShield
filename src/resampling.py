"""
Resampling Module
=================
Applies SMOTE-ENN to handle class imbalance on training data.
SMOTE generates synthetic minority samples, then ENN cleans noisy majority samples.
"""

import logging
from typing import Tuple

import numpy as np
import pandas as pd
from imblearn.combine import SMOTEENN
from imblearn.over_sampling import SMOTE

logger = logging.getLogger(__name__)


def apply_smote_enn(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    config: dict,
) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Apply SMOTE-ENN resampling to the training set.

    SMOTE (Synthetic Minority Oversampling Technique) generates synthetic
    minority class samples. ENN (Edited Nearest Neighbors) then removes
    samples whose class label differs from the majority of their k-nearest
    neighbors, cleaning up noisy decision boundaries.

    Args:
        X_train: Training feature matrix.
        y_train: Training labels.
        config: Configuration dictionary with resampling parameters.

    Returns:
        Tuple of (X_resampled, y_resampled) as DataFrame and Series.
    """
    resample_cfg = config["resampling"]

    # Log original distribution
    original_dist = y_train.value_counts()
    logger.info(
        "Original class distribution — No Churn: %d, Churn: %d (ratio: %.2f)",
        original_dist.get(0, 0),
        original_dist.get(1, 0),
        original_dist.get(1, 0) / max(original_dist.get(0, 1), 1),
    )

    # Apply SMOTE-ENN
    smote_enn = SMOTEENN(
        smote=SMOTE(
            k_neighbors=resample_cfg["smote_k_neighbors"],
            random_state=resample_cfg["random_state"],
        ),
        random_state=resample_cfg["random_state"],
    )

    X_resampled, y_resampled = smote_enn.fit_resample(X_train, y_train)

    # Convert back to DataFrame/Series to preserve column names
    X_resampled = pd.DataFrame(X_resampled, columns=X_train.columns)
    y_resampled = pd.Series(y_resampled, name=y_train.name)

    # Log resampled distribution
    resampled_dist = y_resampled.value_counts()
    logger.info(
        "Resampled class distribution — No Churn: %d, Churn: %d (ratio: %.2f)",
        resampled_dist.get(0, 0),
        resampled_dist.get(1, 0),
        resampled_dist.get(1, 0) / max(resampled_dist.get(0, 1), 1),
    )
    logger.info(
        "Resampling: %d → %d samples (%.1f%% change)",
        len(X_train),
        len(X_resampled),
        ((len(X_resampled) - len(X_train)) / len(X_train)) * 100,
    )

    return X_resampled, y_resampled

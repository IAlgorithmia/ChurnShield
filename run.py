"""
ChurnShield CLI Entry Point
============================
Single command to run any part of the ML pipeline.

Usage:
    python run.py --mode full        # Run complete pipeline
    python run.py --mode train       # Train only
    python run.py --mode evaluate    # Evaluate existing model
    python run.py --mode explain     # Generate SHAP explanations
    python run.py --mode cross-sell  # Run cross-sell scoring
    python run.py --mode retrain     # Run retraining simulation
"""

import argparse
import logging
import sys
from pathlib import Path

from src.data_preprocessing import load_config, preprocess
from src.feature_engineering import engineer_features
from src.resampling import apply_smote_enn
from src.model import train_model, save_model, load_model, log_to_mlflow
from src.evaluation import evaluate_model
from src.explainability import generate_explanations
from src.cross_sell import batch_score
from src.retrain import run_retraining

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)-30s | %(levelname)-7s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("churnshield")


def run_pipeline(mode: str, config_path: str = "config.yaml") -> None:
    """
    Run the specified pipeline mode.

    Args:
        mode: Pipeline mode to execute.
        config_path: Path to configuration file.
    """
    config = load_config(config_path)

    # Ensure output directories exist
    for dir_key in ["model_output", "plots_dir", "reports_dir"]:
        Path(config["paths"][dir_key]).parent.mkdir(parents=True, exist_ok=True)
    Path(config["paths"]["plots_dir"]).mkdir(parents=True, exist_ok=True)
    Path(config["paths"]["reports_dir"]).mkdir(parents=True, exist_ok=True)

    if mode in ("full", "preprocess", "features", "resample", "train"):
        logger.info("=" * 60)
        logger.info("STEP 1: Preprocessing")
        logger.info("=" * 60)
        X_train, X_test, y_train, y_test = preprocess(config)

        logger.info("=" * 60)
        logger.info("STEP 2: Feature Engineering")
        logger.info("=" * 60)
        X_train = engineer_features(X_train, config)
        X_test = engineer_features(X_test, config)

        if mode in ("full", "resample", "train"):
            logger.info("=" * 60)
            logger.info("STEP 3: Resampling (SMOTE-ENN)")
            logger.info("=" * 60)
            X_train_res, y_train_res = apply_smote_enn(X_train, y_train, config)
        else:
            X_train_res, y_train_res = X_train, y_train

        if mode in ("full", "train"):
            logger.info("=" * 60)
            logger.info("STEP 4: Model Training (XGBoost + Focal Loss)")
            logger.info("=" * 60)
            model = train_model(X_train_res, y_train_res, config)
            save_model(model, config["paths"]["model_output"])

            logger.info("=" * 60)
            logger.info("STEP 5: Evaluation")
            logger.info("=" * 60)
            metrics = evaluate_model(model, X_test, y_test, config)

            # Log to MLflow
            log_to_mlflow(model, config, metrics, config["paths"]["plots_dir"])

        if mode == "full":
            logger.info("=" * 60)
            logger.info("STEP 6: SHAP Explanations")
            logger.info("=" * 60)
            model = load_model(config["paths"]["model_output"])
            shap_values = generate_explanations(model, X_test, config)

            logger.info("=" * 60)
            logger.info("STEP 7: Cross-Sell Scoring")
            logger.info("=" * 60)
            y_prob = model.predict_proba(X_test)[:, 1]
            cs_results = batch_score(X_test, y_prob, shap_values, config)
            cs_path = Path(config["paths"]["reports_dir"]) / "cross_sell_results.csv"
            cs_results.to_csv(cs_path, index=False)
            logger.info("Cross-sell results saved to %s", cs_path)

        logger.info("=" * 60)
        logger.info("Pipeline complete!")
        logger.info("=" * 60)
        return

    # Standalone modes (require existing model)
    if mode == "evaluate":
        logger.info("Loading preprocessed data and trained model...")
        X_train, X_test, y_train, y_test = preprocess(config)
        X_test = engineer_features(X_test, config)
        model = load_model(config["paths"]["model_output"])
        metrics = evaluate_model(model, X_test, y_test, config)
        return

    if mode == "explain":
        logger.info("Loading data and generating SHAP explanations...")
        X_train, X_test, y_train, y_test = preprocess(config)
        X_test = engineer_features(X_test, config)
        model = load_model(config["paths"]["model_output"])
        generate_explanations(model, X_test, config)
        return

    if mode == "cross-sell":
        logger.info("Running cross-sell scoring...")
        X_train, X_test, y_train, y_test = preprocess(config)
        X_test = engineer_features(X_test, config)
        model = load_model(config["paths"]["model_output"])
        shap_values = generate_explanations(model, X_test, config)
        y_prob = model.predict_proba(X_test)[:, 1]
        cs_results = batch_score(X_test, y_prob, shap_values, config)
        cs_path = Path(config["paths"]["reports_dir"]) / "cross_sell_results.csv"
        cs_results.to_csv(cs_path, index=False)
        logger.info("Cross-sell results saved to %s", cs_path)
        return

    if mode == "retrain":
        logger.info("Running retraining simulation...")
        X_train, X_test, y_train, y_test = preprocess(config)
        # Combine for windowing (retrain module handles its own splits)
        import pandas as pd
        X_all = pd.concat([X_train, X_test], ignore_index=True)
        y_all = pd.concat([y_train, y_test], ignore_index=True)
        X_all = engineer_features(X_all, config)
        run_retraining(X_all, y_all, config)
        return

    logger.error("Unknown mode: %s", mode)
    sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ChurnShield ML Pipeline")
    parser.add_argument(
        "--mode",
        type=str,
        default="full",
        choices=["full", "preprocess", "features", "resample", "train", "evaluate", "explain", "cross-sell", "retrain"],
        help="Pipeline mode to execute",
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config.yaml",
        help="Path to configuration file",
    )
    args = parser.parse_args()
    run_pipeline(args.mode, args.config)

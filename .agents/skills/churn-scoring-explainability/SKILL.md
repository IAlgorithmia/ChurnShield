---
name: churn-scoring-explainability
description: Use this skill whenever implementing ChurnShield temporal churn scoring, top-risk ranking, cross-sell scoring, SHAP-style explanations, model metadata, retraining runs, or seeded ML demo outputs. It keeps the app honest by making every score explainable, versioned, and action-oriented.
---

# Churn Scoring Explainability

## Purpose
V1 uses deterministic TypeScript scoring that mirrors the planned ML system. The goal is not to fake certainty; it is to preserve the product workflow until a Python training worker is added.

## Scoring Pattern
1. Build temporal features from customer-month snapshots: usage level, usage delta, support pressure, NPS, tenure, payment failures, and engagement decay.
2. Compute a churn probability between 0 and 1 with transparent weighted factors.
3. Rank all active customers in the latest scoring run.
4. Mark the highest 5% as `isTopRisk`; for fewer than 20 customers, mark at least one account if any customer exists.
5. Assign risk tiers: low `<0.35`, medium `0.35-0.59`, high `0.60-0.79`, critical `>=0.80`.
6. Store model version metadata for `SMOTE-ENN` and `custom_loss_weighted_recall` even when v1 scoring is deterministic.

## Explanation Pattern
For each score, store 3-5 explanation rows:
- `feature`: stable machine name such as `usage_delta_pct`.
- `direction`: `increases_risk` or `reduces_risk`.
- `magnitude`: normalized contribution.
- `summary`: plain-language sentence a CSM can use.

## Cross-Sell Rules
Cross-sell score should increase when:
- Churn risk is not critical.
- Usage maturity is high.
- Tenure is above 6 months.
- Payment failures are low.
- Segment/product-fit rules fire.

When churn risk is critical, recommend save actions before expansion actions.

## Retraining Metadata
Monthly retraining runs must show:
- Train and validation windows.
- Accuracy, precision, recall, and PR-AUC.
- Whether accuracy meets the 85% floor.
- Model version used or created.

## Common Mistakes To Avoid
- Do not show a risk score without explanations.
- Do not claim actual SMOTE-ENN training occurred in v1 if it is metadata/simulation.
- Do not optimize for accuracy alone in copy; call out recall/PR-AUC for imbalance.
- Do not let cross-sell recommendations override urgent churn-save work.

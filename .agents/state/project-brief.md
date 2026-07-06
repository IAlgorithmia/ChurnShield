# Project Brief

**Generated:** 2026-06-08T12:37:40.3221531+05:30
**Run Number:** 1
**Improvement Run:** false

---

## Project Name
ChurnShield

## Core Concept
ChurnShield is a multi-role B2B SaaS platform that helps revenue teams identify, explain, and act on customer churn risk before accounts cancel. It combines temporal churn features, imbalance-aware model training, monthly retraining governance, SHAP-powered auditability, and cross-sell scoring into one operational dashboard.

## Problem Statement
Revenue teams often know churn is coming only after usage has already collapsed, and model teams often ship churn scores that are hard for customer-facing teams to trust or act on. ChurnShield solves this by turning customer behavior data into prioritized at-risk cohorts, plain-language drivers, retraining health signals, and recommended save or expansion actions.

## Target Audience
**Primary:** Customer success managers, revenue leaders, and retention operators who need weekly prioritized account actions.
**Secondary:** Data scientists, ML engineers, RevOps analysts, and founders who need model transparency, upload workflows, retraining health, and measurable churn or cross-sell outcomes.

## Confirmed Features
1. SaaS-style application for teams to upload or connect customer data and act on churn risk.
2. Multi-role experience for revenue leaders, customer success managers, data teams, founders, and operators.
3. Full dashboard experience, not only an ML pipeline.
4. Top 5% at-risk customer flagging using temporal features.
5. Churn modeling approach that supports SMOTE-ENN sampling and custom loss weighting for rare churn events.
6. Monthly retraining workflow with sliding-window validation and minimum accuracy monitoring.
7. Cross-sell scoring layer combining ML scores and rules-based business logic.
8. SHAP-powered auditability so users can inspect why each customer was scored as risky or high-potential.

## Suggested Features
1. Role-aware dashboards: executive KPI view, CSM action queue, and data/admin model health console.
2. Customer risk workbench with filters, segment comparisons, explanation cards, and recommended next actions.
3. Data ingestion wizard for CSV upload in v1, with connector-ready architecture for future CRM, billing, support, and product analytics integrations.
4. Model monitoring page showing monthly retraining runs, sliding-window validation metrics, drift indicators, and accuracy floor status.
5. Action tracking so retention and cross-sell tasks can be assigned, marked complete, and tied back to outcomes.
6. Audit log for uploaded datasets, scoring runs, model versions, recommendation changes, and user actions.

## Competitive Landscape
Existing customer success and retention tools such as Gainsight, ChurnZero, Totango, Catalyst, and Vitally provide account health scoring, playbooks, CRM integrations, and CSM workflows. Their gaps are often around model transparency, data-science-grade validation, visible retraining governance, and flexible experimentation with temporal features or class-imbalance strategies. Recent 2026 churn research and market commentary continue to emphasize temporal splits, behavioral cadence features, SHAP/LIME explainability, imbalance handling, and action layers as important differentiators.

## Differentiators
1. Treats churn prediction as an operational workflow, not a hidden score.
2. Makes model trust visible through SHAP drivers, retraining history, validation windows, and accuracy-floor alerts.
3. Prioritizes scarce intervention capacity by explicitly flagging the top 5% highest-risk accounts.
4. Combines downside risk and upside expansion in one account intelligence layer.
5. Gives both business users and data teams the same shared evidence trail.

## Scale & Performance Requirements
V1 should support small-to-mid-market SaaS teams with 5-100 internal users, 1,000-100,000 customer accounts, monthly batch scoring, and interactive dashboards under 2.5s LCP. Data is commercially sensitive because it includes customer identifiers, revenue, usage, support, and churn labels, so access control, encryption, audit logging, and tenant isolation are required.

## Persistence Needs
Persistence is required. ChurnShield must store organizations, users, roles, uploaded datasets, normalized customer profiles, temporal feature snapshots, model versions, scoring runs, churn risk scores, SHAP explanations, cross-sell recommendations, action tasks, retraining metrics, and audit events. Data should be retained until deleted by an admin in v1, with a future retention-policy layer for enterprise customers.

## Monetization Model
B2B SaaS subscription. Pricing can be tiered by number of tracked customer accounts, number of seats, retraining frequency, and advanced integrations.

## Tech Preferences
No user-mandated stack was specified. Recommended default: TypeScript full-stack web application with a modern React frontend, Python ML service for training/scoring, PostgreSQL persistence, background jobs for retraining, and deployment paths that can run locally with Docker and later scale to managed cloud services.

## User-Specified Skills
No specific skills were requested by the user. The workflow-provided planning, skill-creation, implementation, testing, and review agents should be used.

## Additional Context
The user supplied impact goals and proof points to preserve in the product narrative: flagging the top 5% of at-risk customers, reducing monthly churn by 20%, maintaining 85% minimum accuracy through seasonal behavior shifts, and boosting cross-sell by 15% with rules-based ML scoring plus SHAP auditability.

BRAINSTORMING COMPLETE

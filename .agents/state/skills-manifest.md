# Skills Manifest

**Generated:** 2026-06-08T12:50:00+05:30
**Project:** ChurnShield

---

## Available Skills

| Skill Name | Location | Purpose | Source |
|------------|----------|---------|--------|
| nextjs-prisma-tenant-boundaries | `.agents/skills/nextjs-prisma-tenant-boundaries/SKILL.md` | Next.js route handlers, Prisma repositories, tenant scoping, RBAC, migrations, seed data, and healthchecks. | created |
| churn-scoring-explainability | `.agents/skills/churn-scoring-explainability/SKILL.md` | Temporal scoring, top 5% risk ranking, cross-sell rules, SHAP-style explanations, and retraining metadata. | created |
| retention-command-center-ui | `.agents/skills/retention-command-center-ui/SKILL.md` | Dashboard, queue, account workbench, retraining, upload, action UI, responsive behavior, states, and visual polish. | created |

---

## Implementation Agent Usage Guide

### Frontend Agent Skills

**Foundation and UI System**
- Use skill: `retention-command-center-ui` at `.agents/skills/retention-command-center-ui/SKILL.md`
- Specifically for: design tokens, page shell, navigation, loading states, responsive behavior, accessibility, and motion.

**Dashboard**
- Use skill: `retention-command-center-ui` at `.agents/skills/retention-command-center-ui/SKILL.md`
- Specifically for: executive KPI strip, model trust panel, top-risk preview, and cross-sell cards.

**Customer Risk Queue and Detail Workbench**
- Use skill: `retention-command-center-ui` at `.agents/skills/retention-command-center-ui/SKILL.md`
- Specifically for: risk table/card behavior, top 5% emphasis, SHAP driver panels, temporal trends, and action composer.

**Retraining Monitor**
- Use skill: `retention-command-center-ui` at `.agents/skills/retention-command-center-ui/SKILL.md`
- Specifically for: monthly timeline, metric cards, pass/fail accuracy floor states, and run detail presentation.

**Dataset Upload and Actions**
- Use skill: `retention-command-center-ui` at `.agents/skills/retention-command-center-ui/SKILL.md`
- Specifically for: guided upload flow, validation summaries, empty states, and action board transitions.

### Backend Agent Skills

**Database, Auth, RBAC, and API Boundaries**
- Use skill: `nextjs-prisma-tenant-boundaries` at `.agents/skills/nextjs-prisma-tenant-boundaries/SKILL.md`
- Specifically for: all route handlers, Prisma schema implementation, repository queries, seed data, healthcheck, audit logging, and tenant-safe mutations.

**Dataset Upload and Normalization**
- Use skill: `nextjs-prisma-tenant-boundaries` at `.agents/skills/nextjs-prisma-tenant-boundaries/SKILL.md`
- Specifically for: upload validation, tenant-scoped customer upserts, feature snapshot writes, and audit events.

**Temporal Scoring, Explanations, and Cross-Sell**
- Use skill: `churn-scoring-explainability` at `.agents/skills/churn-scoring-explainability/SKILL.md`
- Specifically for: deterministic v1 scoring, top 5% flagging, risk tiers, explanation rows, recommendation rules, and honest model metadata.

**Monthly Retraining**
- Use skill: `churn-scoring-explainability` at `.agents/skills/churn-scoring-explainability/SKILL.md`
- Specifically for: sliding-window metadata, 85% accuracy floor, metric records, and visible pass/fail status.

**Testing and Healthchecks**
- Use skill: `nextjs-prisma-tenant-boundaries` at `.agents/skills/nextjs-prisma-tenant-boundaries/SKILL.md`
- Specifically for: database connectivity tests, route auth/validation tests, safe healthcheck behavior, and migration readiness.

---

## Skill Descriptions

`nextjs-prisma-tenant-boundaries` encodes the backend safety pattern for ChurnShield. It exists because tenant scoping, RBAC, validation, audit logging, and database healthchecks are high-risk areas that must be implemented consistently from the first route.

`churn-scoring-explainability` encodes the v1 scoring contract. It keeps deterministic demo scoring honest, explainable, versioned, and compatible with the planned SMOTE-ENN/custom-loss/retraining narrative without falsely claiming a full offline ML trainer exists in v1.

`retention-command-center-ui` encodes the product’s visual and interaction direction. It keeps the frontend from collapsing into a generic admin dashboard by centering decisions, trust evidence, risk queues, actions, and responsive operational workflows.

SKILLS CREATED

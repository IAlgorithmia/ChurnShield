# Project Plan

**Generated:** 2026-06-08T12:45:00+05:30
**Project:** ChurnShield
**Run Number:** 1

---

## Section 1: Executive Summary
ChurnShield is a full-stack B2B SaaS churn intelligence platform for revenue teams that need to know which accounts are likely to churn, why they are risky, and what action to take next. Its core value proposition is operationalizing churn ML: top-risk prioritization, transparent drivers, monthly retraining governance, and cross-sell recommendations live in one workflow. The primary differentiator is that business users and data teams share the same evidence trail: temporal features, model versions, SHAP-style explanations, validation history, and action outcomes. The commercial outcome is reduced monthly churn, higher expansion conversion, and less time wasted on opaque or stale health scores.

## Section 2: Competitive Analysis
| App | Strengths | Critical Gaps | User Complaints | How We Beat Them |
|-----|-----------|---------------|-----------------|------------------|
| Gainsight | Enterprise customer success suite, AI risk signals, renewal workflows, broad integrations. | Heavy implementation footprint, expensive, model governance can be hidden from non-admin users. | Users cite complexity, too many tabs, and admin overhead. | Smaller-team onboarding, visible model health, explicit top 5% risk queue, and transparent feature drivers. |
| ChurnZero | Real-time customer 360, health scores, playbooks, AI agents, strong CS workflow fit. | Health score logic can require maintenance and may not expose validation or drift evidence. | Some users report rudimentary UI and difficulty trusting generic AI scores. | Show validation windows, confidence, drift, and driver cards next to every account. |
| Totango | SuccessBLOCs, journey templates, fast time-to-value, scalable CS processes. | Less data-science-grade model control and less emphasis on retraining evidence. | Buyers often compare it as lighter but less deep for complex scoring. | Provide guided workflows while preserving ML transparency and audit logs. |
| Vitally | Flexible health scores, goals, reports, modern CS team usability. | Health scoring remains configurable rather than provably predictive by default. | Teams still need to define the right north-star signals themselves. | Ship opinionated churn and cross-sell feature templates with temporal validation. |
| Salesforce/HubSpot scoring | Native CRM context, workflow automation, familiar GTM surfaces. | Scoring is often rule-heavy, fragmented, and weak on model explainability. | Teams struggle to link scores to real predictive evidence. | Dedicated churn workbench with causal-looking but clearly predictive evidence and model auditability. |

Differentiation strategy: ChurnShield should not compete as a generic CS platform. It should be the retention intelligence layer teams can trust because every score has a ranked reason, a model version, a validation window, a retraining status, and an assigned next action.

## Section 3: System Architecture
**Frontend Architecture**
Next.js App Router with TypeScript provides hybrid server/client rendering, colocated API routes, fast local development, and easy deployment. Routes are role-aware but use a shared shell: `/dashboard`, `/customers`, `/customers/[id]`, `/retraining`, `/datasets`, `/actions`, and `/settings`. Server state uses TanStack Query on interactive pages; local state uses React state and URL search params for filters. Components follow a domain-first structure: `components/shell`, `components/dashboard`, `components/customers`, `components/model`, and `components/ui`. Data fetching is server-rendered for initial dashboard shells and client-fetched for filters, uploads, retraining actions, and account workbench updates. Performance uses route-level code splitting, lightweight CSS modules/global CSS, paginated account lists, and bundle discipline under 250 KB initial JS for dashboard routes.

**Backend Architecture**
Next.js Route Handlers provide the v1 backend in TypeScript. API design is REST because the product has clear resource workflows, is easy to test, and can later be exposed to integrations. Service design separates route handlers, validation schemas, service functions, repositories, and scoring logic. Authentication in v1 uses a development session header plus seeded users to keep the product runnable locally; the production interface is designed for Clerk/Auth.js migration. Authorization is RBAC with roles `admin`, `revenue_leader`, `csm`, and `data_scientist`. File handling supports CSV upload with size/type validation, parsed into normalized accounts and monthly feature snapshots. Background jobs are simulated by explicit retraining endpoints in v1 and designed to move to a queue later. Caching is minimal: dashboard summaries can be cached for 60 seconds per tenant, invalidated by scoring, upload, or action updates.

**Database Architecture**
Persistence is required. V1 uses SQLite locally through Prisma because the repo needs to run without external services; the schema is portable to PostgreSQL for staging/prod. Local uses `DATABASE_URL=file:./dev.db`; staging/prod use a managed PostgreSQL URL with the same Prisma models. Required variables: `DATABASE_URL`, `APP_SESSION_SECRET`, `NEXT_PUBLIC_APP_URL`, `MAX_UPLOAD_MB`, and optional `SENTRY_DSN`. Pooling for SQLite is single-process local; PostgreSQL target is max 10 app connections, 5s connection timeout, 30s idle timeout, and provider pooling for serverless. Migrations use `prisma migrate dev` locally and `prisma migrate deploy` in CI/prod. Seed data creates one org, four role users, sample customers, scores, explanations, actions, and retraining history. Healthcheck `/api/health` verifies database connectivity and migration readiness without exposing secrets.

**Infrastructure Architecture**
Local development runs with Node.js and SQLite. Staging/prod target Vercel for the Next.js app plus managed Postgres such as Neon or Supabase. CDN is provided by Vercel for static assets. Secrets live in environment variables managed per environment. Observability uses structured API logs, healthchecks, and Sentry-ready error boundaries. Future ML scale can split scoring into a Python worker, but v1 keeps scoring deterministic and typed in the app backend.

**Security Architecture**
Authentication flow: user selects or sends a dev user identity, middleware resolves user/org, route handlers enforce auth, services enforce role permissions, audit events are written for sensitive actions. Authorization checks occur in both route handlers and service functions for dataset upload, retraining, and settings changes. Input validation uses Zod at every API boundary. Rate limits: uploads 10/hour/org, scoring and retraining 5/hour/org, read APIs 120/min/user. Encryption in transit is HTTPS in hosted environments; encryption at rest is delegated to the database provider for staging/prod. OWASP mitigations include strict validation, safe CSV parsing, content-type checks, CSRF-safe same-origin mutations, no raw SQL string concatenation, secure headers, audit logging, and tenant-scoped queries.

## Section 4: Tech Stack Decision Table
| Layer | Choice | Version | Why This | Why Not Main Alternative |
|-------|--------|---------|----------|--------------------------|
| Frontend Framework | Next.js App Router | 15.x compatible | Full-stack TS, SSR, route handlers, deployable quickly. | Vite SPA would need a separate backend and auth boundary. |
| UI Component Library | Custom components | Internal | Distinct product look, no generic admin template feel. | shadcn would speed setup but risks visual sameness. |
| Styling | CSS variables + CSS modules/global CSS | Native | Fast, portable, expressive, minimal dependency risk. | Tailwind is useful but unnecessary for v1 scope. |
| State (server) | TanStack Query | 5.x | Robust cache, loading/error states, mutations. | SWR is lighter but less structured for action workflows. |
| State (client) | React state + URL params | React 19 compatible | Enough for filters and local UI state. | Zustand would be extra surface area. |
| Backend Framework | Next.js Route Handlers | 15.x compatible | Keeps frontend/backend aligned in one deployable unit. | Express/Nest adds a second service before needed. |
| ORM / Query Builder | Prisma | 6.x | Schema, migrations, seed workflow, SQLite-to-Postgres path. | Drizzle is lighter but Prisma is more complete for rapid schema iteration. |
| Primary Database | SQLite local, PostgreSQL target | SQLite 3 / Postgres 16 | Zero-friction local dev and scalable production path. | MongoDB is weaker for relational tenant/action/audit data. |
| Cache | In-memory per process | V1 | Sufficient for dashboard summaries. | Redis is premature for local v1. |
| Auth Provider | Dev session facade, Auth.js-ready | V1 | Keeps local app usable while preserving auth boundary. | Full external auth setup would slow initial build. |
| Hosting | Vercel + managed Postgres | Current | Best fit for Next.js. | AWS ECS is more operationally heavy. |
| CI/CD | GitHub Actions | Current | Standard lint/test/build pipeline. | Manual deploys are risky. |
| Testing (unit) | Vitest | 3.x | Fast TS unit tests. | Jest requires more config. |
| Testing (E2E) | Playwright | 1.x | Browser validation for dashboard workflows. | Cypress is heavier for this scope. |
| Error Monitoring | Sentry-ready hooks | Current | Production-grade path without blocking local. | Console-only observability misses runtime failures. |

## Section 5: Feature Specifications
#### Feature: Dataset Upload and Normalization
- **User Story:** As a data scientist, I want to upload customer-month data so that ChurnShield can generate risk and cross-sell scores.
- **Acceptance Criteria:** CSV accepts required columns; invalid files show row-level errors; successful upload creates dataset, customers, feature snapshots, audit event, and scoring run.
- **Technical Implementation:** `/api/datasets` validates metadata; `/api/datasets/upload` parses CSV; repository upserts tenant-scoped customers and feature snapshots.
- **Database Impact:** `datasets`, `customers`, `feature_snapshots`, `audit_events`.
- **UI Behavior:** Guided upload card, sample schema hint, validation summary, success transition to scoring results.
- **Edge Cases:** Missing customer ID, duplicate month rows, oversized file, malformed dates, mixed tenants.
- **Performance Notes:** Stream or chunk parse for large files; v1 caps uploads to 10 MB.

#### Feature: Top 5% At-Risk Customer Queue
- **User Story:** As a CSM, I want a prioritized account queue so that I focus on the customers most likely to churn.
- **Acceptance Criteria:** Queue ranks active customers by churn probability; top 5% is visibly flagged; filters preserve sort; each row links to details.
- **Technical Implementation:** `/api/customers` supports filters and pagination; scoring service stores `isTopRisk`.
- **Database Impact:** `scores` with `churn_probability`, `risk_tier`, `is_top_risk`.
- **UI Behavior:** High-contrast queue, risk badges, segment filters, owner filters, saved view defaults.
- **Edge Cases:** Fewer than 20 customers, tied scores, stale scoring run.
- **Performance Notes:** Indexed by org, run, risk tier, probability.

#### Feature: Temporal Churn Scoring
- **User Story:** As a revenue leader, I want scores based on behavior changes over time so that risk is not a stale health score.
- **Acceptance Criteria:** Feature snapshots include rolling usage, month-over-month change, tenure, support pressure, billing risk, and engagement decay; scoring run records model version.
- **Technical Implementation:** TypeScript scoring module mirrors temporal feature strategy and exposes a future Python-worker boundary.
- **Database Impact:** `feature_snapshots`, `model_versions`, `scoring_runs`, `scores`.
- **UI Behavior:** Score cards show current risk and temporal driver deltas.
- **Edge Cases:** New customers with sparse history, seasonal usage, missing support data.
- **Performance Notes:** Batch score per dataset/run, store results for reads.

#### Feature: SMOTE-ENN and Custom Loss Training Narrative
- **User Story:** As a data scientist, I want model metadata to show imbalance handling so that rare churn predictions are auditable.
- **Acceptance Criteria:** Model version records sampling strategy, loss strategy, target metric, validation window, and minimum accuracy threshold.
- **Technical Implementation:** V1 simulates metadata and metrics; later worker performs actual training.
- **Database Impact:** `model_versions`, `retraining_runs`.
- **UI Behavior:** Model card explains sampling, custom loss, and validation status in plain language.
- **Edge Cases:** Class imbalance too severe, no positive churn labels.
- **Performance Notes:** Training is asynchronous in future; v1 run is explicit and fast.

#### Feature: Monthly Retraining and Sliding-Window Validation
- **User Story:** As a data scientist, I want monthly retraining evidence so that seasonal shifts do not silently degrade accuracy.
- **Acceptance Criteria:** Retraining page lists monthly runs, train/validation windows, accuracy, precision, recall, PR-AUC, and whether accuracy is above 85%.
- **Technical Implementation:** `/api/retraining` lists runs; `/api/retraining/run` creates a new run and audit event.
- **Database Impact:** `retraining_runs`, `model_versions`, `audit_events`.
- **UI Behavior:** Timeline with pass/fail accuracy floor, metric sparklines, run detail drawer.
- **Edge Cases:** No prior runs, failed run, metric below threshold.
- **Performance Notes:** Use stored run metrics; no expensive recompute on page load.

#### Feature: SHAP-Powered Auditability
- **User Story:** As a CSM, I want to know why an account is risky so that I can personalize outreach.
- **Acceptance Criteria:** Every score has top positive and negative drivers with direction, magnitude, and plain-language explanation.
- **Technical Implementation:** Store SHAP-style explanations from scoring module; `/api/customers/[id]` returns driver cards.
- **Database Impact:** `explanations`.
- **UI Behavior:** Driver waterfall-style panel and explanation chips.
- **Edge Cases:** Missing driver, conflicting drivers, stale explanation.
- **Performance Notes:** Explanations stored as JSON for fast detail reads.

#### Feature: Cross-Sell Scoring Layer
- **User Story:** As a revenue leader, I want expansion recommendations so that teams do not only work defensive churn.
- **Acceptance Criteria:** Accounts receive cross-sell score, recommended product, rules fired, and confidence; dashboard tracks expansion opportunity.
- **Technical Implementation:** Rules engine combines usage maturity, segment, risk level, and product gaps.
- **Database Impact:** `recommendations`.
- **UI Behavior:** Expansion cards and account-level recommendation panel.
- **Edge Cases:** High churn and high cross-sell conflict, unknown product fit.
- **Performance Notes:** Precompute with scoring run.

#### Feature: Action Tracking
- **User Story:** As a CSM, I want to assign and complete save or expansion actions so that predictions become measurable work.
- **Acceptance Criteria:** Create/update/complete actions; actions link to customer, score, recommendation, owner, due date, and outcome.
- **Technical Implementation:** `/api/actions` REST endpoints with RBAC and audit logs.
- **Database Impact:** `actions`, `audit_events`.
- **UI Behavior:** Kanban-lite action list, customer detail action composer, completion modal.
- **Edge Cases:** Deleted owner, overdue action, duplicate action.
- **Performance Notes:** Index by org, owner, status, due date.

#### Feature: Role-Aware Dashboards
- **User Story:** As any role, I want the homepage to emphasize my decisions so that I do not hunt through irrelevant metrics.
- **Acceptance Criteria:** Dashboard shows churn KPI, top-risk count, model health, cross-sell opportunity, and role-specific next actions.
- **Technical Implementation:** `/api/dashboard/summary` aggregates latest scoring run and open actions.
- **Database Impact:** Reads `scores`, `customers`, `actions`, `retraining_runs`, `recommendations`.
- **UI Behavior:** Executive strip, risk map, model trust panel, action queue preview.
- **Edge Cases:** Empty tenant, no scoring run, stale model.
- **Performance Notes:** Cache summary for 60 seconds per org.

## Section 6: Database Schema
#### Table: organizations
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Tenant identifier. |
| name | text | NOT NULL | Organization name. |
| created_at | datetime | NOT NULL | Creation timestamp. |

Relationships: owns all tenant data. Indexes: primary key.

#### Table: users
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | User identifier. |
| organization_id | uuid/text | FOREIGN KEY | Tenant scope. |
| name | text | NOT NULL | Display name. |
| email | text | UNIQUE, NOT NULL | Login identity. |
| role | text | NOT NULL | RBAC role. |

Relationships: belongs to organization; owns actions. Indexes: `organization_id`, `email`.

#### Table: datasets
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Dataset upload. |
| organization_id | uuid/text | FOREIGN KEY | Tenant scope. |
| name | text | NOT NULL | Dataset name. |
| status | text | NOT NULL | uploaded, processed, failed. |
| row_count | integer | NOT NULL | Parsed row count. |
| uploaded_by_id | uuid/text | FOREIGN KEY | User who uploaded. |
| created_at | datetime | NOT NULL | Upload time. |

Relationships: has feature snapshots and scoring runs. Indexes: `organization_id, created_at`.

#### Table: customers
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Internal account ID. |
| organization_id | uuid/text | FOREIGN KEY | Tenant scope. |
| external_id | text | NOT NULL | Source customer ID. |
| name | text | NOT NULL | Account name. |
| segment | text | NOT NULL | SMB, mid-market, enterprise. |
| owner_id | uuid/text | FOREIGN KEY NULL | Assigned CSM. |
| mrr | decimal | NOT NULL | Monthly recurring revenue. |
| status | text | NOT NULL | active, churned, paused. |

Relationships: has snapshots, scores, recommendations, actions. Indexes: unique `organization_id, external_id`; `organization_id, segment`; `owner_id`.

#### Table: feature_snapshots
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Customer-month feature row. |
| organization_id | uuid/text | FOREIGN KEY | Tenant scope. |
| dataset_id | uuid/text | FOREIGN KEY | Source dataset. |
| customer_id | uuid/text | FOREIGN KEY | Account. |
| snapshot_month | text | NOT NULL | YYYY-MM month. |
| usage_30d | integer | NOT NULL | Usage count. |
| usage_delta_pct | decimal | NOT NULL | Month-over-month change. |
| support_tickets_30d | integer | NOT NULL | Recent ticket count. |
| nps | integer | NULL | Satisfaction signal. |
| tenure_months | integer | NOT NULL | Tenure. |
| payment_failures_90d | integer | NOT NULL | Billing friction. |

Relationships: belongs to customer and dataset. Indexes: unique `customer_id, snapshot_month`; `organization_id, snapshot_month`.

#### Table: model_versions
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Model version. |
| organization_id | uuid/text | FOREIGN KEY | Tenant scope. |
| version | text | NOT NULL | Human version label. |
| sampling_strategy | text | NOT NULL | SMOTE-ENN metadata. |
| loss_strategy | text | NOT NULL | Custom loss metadata. |
| min_accuracy | decimal | NOT NULL | Accuracy floor. |
| created_at | datetime | NOT NULL | Version creation. |

Relationships: has scoring and retraining runs. Indexes: `organization_id, created_at`.

#### Table: scoring_runs
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Batch scoring run. |
| organization_id | uuid/text | FOREIGN KEY | Tenant scope. |
| dataset_id | uuid/text | FOREIGN KEY | Dataset scored. |
| model_version_id | uuid/text | FOREIGN KEY | Model used. |
| status | text | NOT NULL | completed or failed. |
| scored_at | datetime | NOT NULL | Run timestamp. |

Relationships: has scores. Indexes: `organization_id, scored_at`.

#### Table: scores
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Score row. |
| organization_id | uuid/text | FOREIGN KEY | Tenant scope. |
| scoring_run_id | uuid/text | FOREIGN KEY | Run. |
| customer_id | uuid/text | FOREIGN KEY | Account. |
| churn_probability | decimal | NOT NULL | 0-1 churn score. |
| risk_tier | text | NOT NULL | low, medium, high, critical. |
| is_top_risk | boolean | NOT NULL | Top 5% flag. |
| confidence | decimal | NOT NULL | Score confidence. |

Relationships: has explanations and recommendations. Indexes: `organization_id, scoring_run_id, churn_probability`; `customer_id`.

#### Table: explanations
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Explanation row. |
| score_id | uuid/text | FOREIGN KEY | Score. |
| feature | text | NOT NULL | Driver name. |
| direction | text | NOT NULL | increases_risk or reduces_risk. |
| magnitude | decimal | NOT NULL | Driver strength. |
| summary | text | NOT NULL | Plain-language reason. |

Relationships: belongs to score. Indexes: `score_id`.

#### Table: recommendations
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Cross-sell recommendation. |
| organization_id | uuid/text | FOREIGN KEY | Tenant scope. |
| score_id | uuid/text | FOREIGN KEY | Related score. |
| customer_id | uuid/text | FOREIGN KEY | Account. |
| product | text | NOT NULL | Recommended product. |
| score | decimal | NOT NULL | 0-1 cross-sell score. |
| rules_fired | json/text | NOT NULL | Rules evidence. |
| status | text | NOT NULL | open, accepted, dismissed. |

Relationships: can create actions. Indexes: `organization_id, score`; `customer_id`.

#### Table: actions
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Workflow action. |
| organization_id | uuid/text | FOREIGN KEY | Tenant scope. |
| customer_id | uuid/text | FOREIGN KEY | Account. |
| owner_id | uuid/text | FOREIGN KEY | Assigned user. |
| type | text | NOT NULL | save, cross_sell, research. |
| status | text | NOT NULL | open, in_progress, complete. |
| title | text | NOT NULL | Action title. |
| due_date | datetime | NULL | Due date. |
| outcome | text | NULL | Completion outcome. |

Relationships: belongs to customer and user. Indexes: `organization_id, status, due_date`; `owner_id`.

#### Table: retraining_runs
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Retraining run. |
| organization_id | uuid/text | FOREIGN KEY | Tenant scope. |
| model_version_id | uuid/text | FOREIGN KEY | Model version. |
| train_window_start | text | NOT NULL | YYYY-MM. |
| train_window_end | text | NOT NULL | YYYY-MM. |
| validation_window_start | text | NOT NULL | YYYY-MM. |
| validation_window_end | text | NOT NULL | YYYY-MM. |
| accuracy | decimal | NOT NULL | Validation accuracy. |
| precision | decimal | NOT NULL | Validation precision. |
| recall | decimal | NOT NULL | Validation recall. |
| pr_auc | decimal | NOT NULL | PR-AUC. |
| passed_accuracy_floor | boolean | NOT NULL | Accuracy >= 85%. |
| status | text | NOT NULL | completed or failed. |

Relationships: belongs to model version. Indexes: `organization_id, validation_window_end`.

#### Table: audit_events
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | uuid/text | PRIMARY KEY | Audit event. |
| organization_id | uuid/text | FOREIGN KEY | Tenant scope. |
| actor_id | uuid/text | FOREIGN KEY NULL | User. |
| event_type | text | NOT NULL | Action type. |
| entity_type | text | NOT NULL | Entity changed. |
| entity_id | text | NOT NULL | Entity ID. |
| metadata | json/text | NOT NULL | Event context. |
| created_at | datetime | NOT NULL | Event time. |

Relationships: tenant audit trail. Indexes: `organization_id, created_at`; `entity_type, entity_id`.

**Database Connectivity Plan**
- Database type/provider and driver/ORM: Prisma with SQLite local and PostgreSQL production target.
- Environment variables: `DATABASE_URL`, `APP_SESSION_SECRET`, `NEXT_PUBLIC_APP_URL`, `MAX_UPLOAD_MB`, `SENTRY_DSN`.
- Pooling settings: SQLite local single connection; Postgres production max 10 app connections with provider pooling, 5s connect timeout, 30s idle timeout.
- Migration command and rollback command: `npx prisma migrate dev` local, `npx prisma migrate deploy` prod; rollback by reverting migration and redeploying from backup or forward-fix migration.
- Seed data command: `npx prisma db seed`.
- Healthcheck endpoint or diagnostic command: `GET /api/health`, plus `npx prisma migrate status`.
- Required automated tests: successful Prisma query, missing `DATABASE_URL` failure, healthcheck response, and migration status check.

## Section 7: API Contract
#### GET /api/health
- **Auth Required:** no.
- **Request Body / Params:** none.
- **Success Response:** 200 `{ "ok": true, "database": "connected", "timestamp": "ISO" }`.
- **Error Responses:** 503 `{ "ok": false, "database": "unavailable" }`.
- **Rate Limit:** 60/min/IP.
- **Notes:** Must not leak database URL or secrets.

#### GET /api/session
- **Auth Required:** no in local v1.
- **Request Body / Params:** optional `x-demo-user` header.
- **Success Response:** 200 `{ "user": { "id": "string", "name": "string", "email": "string", "role": "string" }, "organization": { "id": "string", "name": "string" } }`.
- **Error Responses:** 404 if demo user missing.
- **Rate Limit:** 120/min/user.
- **Notes:** Facade for future auth provider.

#### GET /api/dashboard/summary
- **Auth Required:** yes, all roles.
- **Request Body / Params:** none.
- **Success Response:** 200 with churn KPIs, top-risk count, model health, cross-sell opportunity, and action summary.
- **Error Responses:** 401, 403, 500.
- **Rate Limit:** 120/min/user.
- **Notes:** Tenant-scoped and cached for 60 seconds.

#### GET /api/customers
- **Auth Required:** yes, all roles.
- **Request Body / Params:** `riskTier`, `segment`, `ownerId`, `query`, `page`, `pageSize`.
- **Success Response:** 200 `{ "items": [...], "page": 1, "pageSize": 25, "total": 100 }`.
- **Error Responses:** 400 validation, 401, 403.
- **Rate Limit:** 120/min/user.
- **Notes:** Default sort by churn probability descending.

#### GET /api/customers/[id]
- **Auth Required:** yes, all roles.
- **Request Body / Params:** path `id`.
- **Success Response:** 200 customer detail with latest score, explanations, recommendations, snapshots, and actions.
- **Error Responses:** 404 not found, 401, 403.
- **Rate Limit:** 120/min/user.
- **Notes:** Must enforce organization scope.

#### POST /api/datasets/upload
- **Auth Required:** yes, `admin` or `data_scientist`.
- **Request Body / Params:** multipart CSV file and dataset name.
- **Success Response:** 201 `{ "datasetId": "string", "rowCount": 123, "scoringRunId": "string" }`.
- **Error Responses:** 400 schema error, 413 file too large, 415 unsupported type, 403.
- **Rate Limit:** 10/hour/org.
- **Notes:** Creates audit event and scoring run.

#### GET /api/retraining
- **Auth Required:** yes, all roles.
- **Request Body / Params:** none.
- **Success Response:** 200 `{ "runs": [...] }`.
- **Error Responses:** 401, 403.
- **Rate Limit:** 120/min/user.
- **Notes:** Sort newest first.

#### POST /api/retraining/run
- **Auth Required:** yes, `admin` or `data_scientist`.
- **Request Body / Params:** optional validation window override.
- **Success Response:** 202 `{ "runId": "string", "status": "completed", "passedAccuracyFloor": true }`.
- **Error Responses:** 400 insufficient data, 403, 429.
- **Rate Limit:** 5/hour/org.
- **Notes:** V1 creates deterministic run metrics.

#### GET /api/actions
- **Auth Required:** yes, all roles.
- **Request Body / Params:** `status`, `ownerId`, `type`.
- **Success Response:** 200 `{ "items": [...] }`.
- **Error Responses:** 400, 401, 403.
- **Rate Limit:** 120/min/user.
- **Notes:** CSMs default to own actions.

#### POST /api/actions
- **Auth Required:** yes, all roles.
- **Request Body / Params:** `{ "customerId": "string", "ownerId": "string", "type": "save|cross_sell|research", "title": "string", "dueDate": "ISO|null" }`.
- **Success Response:** 201 action object.
- **Error Responses:** 400, 401, 403, 404 customer/owner missing.
- **Rate Limit:** 60/min/user.
- **Notes:** Writes audit event.

#### PATCH /api/actions/[id]
- **Auth Required:** yes, owner, admin, or revenue leader.
- **Request Body / Params:** status, title, ownerId, dueDate, outcome.
- **Success Response:** 200 updated action object.
- **Error Responses:** 400, 401, 403, 404.
- **Rate Limit:** 60/min/user.
- **Notes:** Completion requires outcome.

## Section 8: UI/UX Specification
#### Screen: Dashboard
- **Route:** `/dashboard`
- **Purpose:** Show executive KPIs, top-risk urgency, model trust, and next actions.
- **Layout:** Left rail navigation, top role switcher, KPI strip, risk queue preview, model health card, cross-sell opportunity panel.
- **Components:** Metric cards, risk heat strip, retraining status badge, action preview list.
- **Responsive Behavior:** Mobile collapses rail into bottom nav; cards stack; risk queue becomes horizontal cards.
- **Loading States:** Skeleton cards with shimmer.
- **Empty States:** "Upload your first dataset" panel.
- **Error States:** Inline retry cards.
- **Animations & Micro-interactions:** Staggered card reveal, score bars fill on load, risk pulse only for critical counts.
- **Key Design Decisions:** Looks like a command center with calm urgency, not a spreadsheet.

#### Screen: Customer Risk Queue
- **Route:** `/customers`
- **Purpose:** Prioritize top-risk and expansion accounts.
- **Layout:** Filter rail, searchable table/card hybrid, sticky top 5% explanation banner.
- **Components:** Risk table, segment filters, owner filter, top-risk badge, cross-sell badge.
- **Responsive Behavior:** Table becomes cards under tablet width.
- **Loading States:** Row skeletons.
- **Empty States:** "No accounts match this filter."
- **Error States:** Retry and clear filters action.
- **Animations & Micro-interactions:** Rows gently rise on filter changes; badges count upward.
- **Key Design Decisions:** Top 5% cohort is treated as a work queue, not just a metric.

#### Screen: Customer Detail Workbench
- **Route:** `/customers/[id]`
- **Purpose:** Explain risk and choose the next save or expansion action.
- **Layout:** Account header, churn score, driver panel, temporal trend, recommendations, action composer.
- **Components:** Driver waterfall, feature snapshot chart, recommendation cards, action timeline.
- **Responsive Behavior:** Detail columns stack; action composer remains visible after score.
- **Loading States:** Detail skeleton.
- **Empty States:** No recommendations message.
- **Error States:** Not-found screen or retry.
- **Animations & Micro-interactions:** Driver bars animate by magnitude; action completion has subtle confirmation.
- **Key Design Decisions:** Pairs every prediction with an action.

#### Screen: Retraining Monitor
- **Route:** `/retraining`
- **Purpose:** Show whether the model remains accurate through seasonal shifts.
- **Layout:** Accuracy-floor hero, monthly run timeline, metrics grid, run detail drawer.
- **Components:** Sliding-window timeline, metric cards, run table, trigger retraining button.
- **Responsive Behavior:** Timeline scrolls horizontally on mobile.
- **Loading States:** Timeline skeleton.
- **Empty States:** Seeded first-run prompt.
- **Error States:** Failed retraining alert.
- **Animations & Micro-interactions:** Accuracy line draws in; pass/fail badges flip.
- **Key Design Decisions:** Makes model governance understandable to non-ML users.

#### Screen: Dataset Upload
- **Route:** `/datasets`
- **Purpose:** Upload customer data and inspect processing history.
- **Layout:** Upload wizard, schema reference, dataset history.
- **Components:** Drop zone, validation report, sample schema, upload table.
- **Responsive Behavior:** Wizard stacks above schema.
- **Loading States:** Parsing progress.
- **Empty States:** First-upload guidance.
- **Error States:** Row-level validation report.
- **Animations & Micro-interactions:** Drop zone reacts to drag; success sweeps into scoring summary.
- **Key Design Decisions:** Data onboarding feels safe and reversible.

#### Screen: Actions
- **Route:** `/actions`
- **Purpose:** Track retention and expansion work.
- **Layout:** Status columns plus filters.
- **Components:** Action cards, owner filter, completion modal.
- **Responsive Behavior:** Columns become tabs on mobile.
- **Loading States:** Card skeletons.
- **Empty States:** "No open actions. Your future self is suspiciously relaxed."
- **Error States:** Retry action list.
- **Animations & Micro-interactions:** Cards slide between statuses.
- **Key Design Decisions:** Keeps predictions accountable.

**UI System:**
- Color palette: `#071A1F` deep ink background, `#F4E9D8` warm canvas, `#E85D3F` risk ember, `#2F9C95` retention teal, `#E9B44C` caution gold, `#6E7F80` slate text.
- Typography: display font "Space Grotesk"; body font "Aptos" fallback; dashboard numerals use tabular settings.
- Spacing system: 4px base with 8, 12, 16, 24, 32, 48, 64 scale.
- Component customization: rounded 20px panels, thin dark borders, warm shadows, high-density but breathable tables.
- Motion principles: purposeful load reveals, score transitions, and status changes only; no decorative constant motion.

## Section 9: Implementation Phases
#### Phase 1: Foundation
- (F) Build Next.js shell, navigation, UI system, responsive layout, loading/error primitives.
- (B) Configure Prisma schema, seed data, session facade, healthcheck, and repository structure.
- (F+B) Define typed API client contracts matching Section 7.

#### Phase 2: Core Features
- (F) Implement dashboard, customer queue, customer detail, actions UI.
- (B) Implement dashboard, customer, action, scoring, explanation, and recommendation APIs.
- (F+B) Connect real API data to all core screens.

#### Phase 3: Advanced Features & Polish
- (F) Implement dataset upload UI, retraining monitor, model trust explanations, animation polish.
- (B) Implement upload parsing, deterministic scoring run, retraining run, audit events.
- (F+B) Validate role-specific behavior and empty/error states.

#### Phase 4: Performance, Security Hardening & Pre-launch
- (F) Accessibility pass, responsive QA, bundle review, error boundary verification.
- (B) Input validation, RBAC checks, rate-limit stubs, tenant scoping tests, health/migration checks.
- (F+B) Run lint, tests, build, and document known limitations.

## Section 10: Performance Targets
| Metric | Target | Measurement Method |
|--------|--------|-------------------|
| LCP | < 2.5s | Lighthouse |
| FID / INP | < 100ms | Lighthouse |
| CLS | < 0.1 | Lighthouse |
| API p95 latency | < 200ms for seeded data | Route timing tests |
| API p99 latency | < 500ms for seeded data | Route timing tests |
| Max concurrent users (v1) | 100 internal users | Load test |
| Uptime SLA | 99.9% hosted target | Uptime monitor |

## Section 11: Security Checklist
- [ ] Every route handler resolves organization scope before querying data.
- [ ] Dataset upload validates content type, extension, size, required columns, and row count.
- [ ] CSV values are treated as data only and never rendered as HTML.
- [ ] Mutations require role checks in services, not only UI hiding.
- [ ] Audit events record upload, scoring, retraining, action create/update/complete.
- [ ] Healthcheck exposes status only, not credentials or stack traces.
- [ ] Zod validates all request bodies and query params.
- [ ] Rate-limit guard protects upload and retraining endpoints.
- [ ] Error responses use safe messages without leaking internals.
- [ ] Production deployment requires HTTPS and managed encrypted storage.

## Section 12: Deployment & DevOps Plan
- Environment strategy: local uses SQLite and seeded demo data; staging/prod use managed Postgres and provider env vars.
- Container/Docker strategy: optional Dockerfile after v1; primary dev path is Node.js scripts.
- CI/CD pipeline steps: install dependencies, generate Prisma client, migrate status, lint, unit tests, build, deploy.
- Database migration execution: local `prisma migrate dev`; prod `prisma migrate deploy` before app release.
- Environment variable management: `.env.local` for dev, platform secrets for staging/prod.
- Rollback procedure: pause deploy, restore DB backup if migration destructive, redeploy previous build, run healthcheck, inspect audit logs.
- Healthcheck endpoints: `/api/health`.
- Monitoring alerts: healthcheck failure pages; error rate > 2% warning; upload failures > 10% warning; retraining accuracy below 85% warning.

## Section 13: What Makes This App Exceptional
ChurnShield is exceptional because it treats trust as a first-class product surface. First, the top 5% risk queue turns model output into weekly operational focus. Second, each account detail page pairs SHAP-style drivers with concrete actions, so CSMs know what to say. Third, the retraining monitor makes seasonal model decay visible to leaders without forcing them to read notebooks. Fourth, cross-sell and churn are shown together so teams can balance save motions and expansion motions. Fifth, the codebase is intentionally layered so the deterministic v1 scoring engine can become a Python/ML worker later without rewriting the product.

PLANNING COMPLETE

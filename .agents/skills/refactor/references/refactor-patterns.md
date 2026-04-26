# Refactor Patterns (TypeScript)

Use these patterns to improve maintainability without changing behavior.

## 1) Extract Function

### Before
```ts
export function scoreCustomer(tenure: number, charges: number): number {
  const normalizedTenure = Math.min(tenure / 72, 1);
  const normalizedCharges = Math.min(charges / 150, 1);
  const weighted = normalizedTenure * 0.4 + normalizedCharges * 0.6;
  return Number((weighted * 100).toFixed(2));
}
```

### After
```ts
function normalize(value: number, max: number): number {
  return Math.min(value / max, 1);
}

function toScore(weighted: number): number {
  return Number((weighted * 100).toFixed(2));
}

export function scoreCustomer(tenure: number, charges: number): number {
  const normalizedTenure = normalize(tenure, 72);
  const normalizedCharges = normalize(charges, 150);
  return toScore(normalizedTenure * 0.4 + normalizedCharges * 0.6);
}
```

## 2) Extract Module / Service

### Before
```ts
export async function getDashboardSummary(userId: string) {
  const profile = await db.query("SELECT * FROM users WHERE id = $1", [userId]);
  const churn = await db.query("SELECT * FROM churn_scores WHERE user_id = $1", [userId]);
  return { profile: profile.rows[0], churn: churn.rows[0] };
}
```

### After
```ts
// src/services/dashboard-repository.ts
export async function getUserProfile(userId: string) {
  return db.query("SELECT * FROM users WHERE id = $1", [userId]);
}

export async function getUserChurnScore(userId: string) {
  return db.query("SELECT * FROM churn_scores WHERE user_id = $1", [userId]);
}

// src/services/dashboard-service.ts
import { getUserProfile, getUserChurnScore } from "./dashboard-repository";

export async function getDashboardSummary(userId: string) {
  const [profile, churn] = await Promise.all([
    getUserProfile(userId),
    getUserChurnScore(userId),
  ]);

  return { profile: profile.rows[0], churn: churn.rows[0] };
}
```

## 3) Replace Magic Number with Named Constant

### Before
```ts
if (score >= 0.65) {
  return "high-risk";
}
```

### After
```ts
const HIGH_RISK_THRESHOLD = 0.65;

if (score >= HIGH_RISK_THRESHOLD) {
  return "high-risk";
}
```

## 4) Introduce Parameter Object

### Before
```ts
export function scheduleRetrain(windowDays: number, minAccuracy: number, maxRows: number) {
  // ...
}
```

### After
```ts
type RetrainPolicy = {
  windowDays: number;
  minAccuracy: number;
  maxRows: number;
};

export function scheduleRetrain(policy: RetrainPolicy) {
  const { windowDays, minAccuracy, maxRows } = policy;
  // ...
}
```

## 5) Remove Duplication (DRY)

### Before
```ts
export function buildPredictionUrl(customerId: string): string {
  return `/api/predictions/${customerId}`;
}

export function buildExplanationUrl(customerId: string): string {
  return `/api/explanations/${customerId}`;
}
```

### After
```ts
function buildApiUrl(resource: "predictions" | "explanations", customerId: string): string {
  return `/api/${resource}/${customerId}`;
}

export function buildPredictionUrl(customerId: string): string {
  return buildApiUrl("predictions", customerId);
}

export function buildExplanationUrl(customerId: string): string {
  return buildApiUrl("explanations", customerId);
}
```

## 6) Rename for Clarity

### Before
```ts
const d = getCustomerData(id);
const r = computeRisk(d);
```

### After
```ts
const customerData = getCustomerData(customerId);
const churnRiskScore = computeRisk(customerData);
```

## 7) Delete Dead Code

### Before
```ts
export function getLabel(score: number): string {
  if (score > 0.8) return "critical";
  if (score > 0.6) return "high";

  if (false) {
    return "legacy";
  }

  return "standard";
}
```

### After
```ts
export function getLabel(score: number): string {
  if (score > 0.8) return "critical";
  if (score > 0.6) return "high";
  return "standard";
}
```

## 8) Split Long Function

### Before
```ts
export async function processCustomer(customerId: string) {
  const customer = await loadCustomer(customerId);
  validateCustomer(customer);
  const features = buildFeatures(customer);
  const prediction = await runModel(features);
  const crossSell = computeCrossSell(customer, prediction);
  await savePrediction(customerId, prediction, crossSell);
  await emitAuditEvent(customerId, prediction);
  return { prediction, crossSell };
}
```

### After
```ts
async function prepareFeatures(customerId: string) {
  const customer = await loadCustomer(customerId);
  validateCustomer(customer);
  return { customer, features: buildFeatures(customer) };
}

async function scoreCustomer(features: Record<string, number>) {
  return runModel(features);
}

async function persistResults(customerId: string, prediction: number, crossSell: string[]) {
  await savePrediction(customerId, prediction, crossSell);
  await emitAuditEvent(customerId, prediction);
}

export async function processCustomer(customerId: string) {
  const { customer, features } = await prepareFeatures(customerId);
  const prediction = await scoreCustomer(features);
  const crossSell = computeCrossSell(customer, prediction);
  await persistResults(customerId, prediction, crossSell);
  return { prediction, crossSell };
}
```
